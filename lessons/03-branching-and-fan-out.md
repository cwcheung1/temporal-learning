# 3. Branching and fan-out

*New to this project? Read [02 — Signals](02-signals-human-in-the-loop.md) first.*

**Jargon buster — new terms this lesson's code uses:**

- **Fan-out** — starting multiple Activity calls *before* awaiting any of
  them, so they run concurrently instead of one-at-a-time.
- **`asyncio.gather(...)`** — Python stdlib primitive that awaits several
  coroutines together and returns their results as a list, in the order you
  passed them in (not in whichever order they actually finish).

## Concept

Once `wait_condition` unblocks (lesson 2), `run()` branches on
`self._decision` with plain Python `if`/`elif`/`else` (`workflows.py:65-95`)
— Temporal has no special branching API, because Workflow code is just
Python. Only the `"approve"` branch fans out: it calls three
`workflow.execute_activity(...)` calls inside one `asyncio.gather(...)`, so
all three are scheduled together and the Workflow proceeds only once *all
three* complete.

Concrete counts from our test run — same code, three different `decision`
values:

| applicant | decision | Activities run | fan-out? |
|---|---|---|---|
| 1 | approve | `open_account`, `schedule_disbursement`, `send_welcome_email` | yes — all 3 together |
| 2 | reject | `send_rejection_email` | no — just 1 |
| 3 | escalate | `notify_manager` | no — just 1 |

## Disambiguating "concurrent"

"Concurrent" here means *scheduled without waiting on each other* — not
"guaranteed to execute at the literal same instant on separate CPU cores." A
single worker process still runs them on one `asyncio` event loop, interleaved
cooperatively. If you scaled to multiple worker processes on the same task
queue, Temporal would distribute the three Activity Tasks across whichever
workers are free — the Workflow code doesn't change either way.

## Look at

- `workflows.py:65-95` — the `if self._decision == "approve": ... asyncio.gather(...)` block

## Run this

```bash
uv run python starter.py --applicant-id 5 --loan-amount 50000
uv run python decide.py loan-application-5 approve
```

Watch that workflow's Event History in the UI — three `ActivityTaskScheduled`
events appear close together for `open_account`, `schedule_disbursement`, and
`send_welcome_email`, rather than each waiting for the previous
`ActivityTaskCompleted` before the next `...Scheduled` event shows up (which
is what three sequential `await`s, instead of one `gather`, would look like).

## You'll know it clicked when

Before running it, you can predict whether the `reject` and `escalate`
branches will show 1 or 3 `ActivityTaskScheduled` events in history — and
why.
