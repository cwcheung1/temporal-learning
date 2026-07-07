# 1. Workflows and Activities

**Jargon buster — new terms this lesson's code uses:**

- **Workflow** — Temporal's specific meaning, not "a business process" in the
  abstract. It's the orchestration function (`LoanApplicationWorkflow.run` in
  `workflows.py`) that Temporal can *replay* from history to reconstruct
  exactly where it was after a worker crash or restart.
- **Activity** — a unit of actual, non-deterministic work (an HTTP call, a
  database write, reading the clock). Temporal automatically retries a failed
  Activity; it does not retry Workflow code the same way.
- **Task Queue** — the named channel a Worker polls for work. This project
  uses one queue, `"loan-application-task-queue"` (see `worker.py`).
- **`start_to_close_timeout`** — the max wall-clock time one Activity attempt
  is allowed to run before Temporal considers it failed and (per retry
  policy) tries again.

## Concept

A Workflow orchestrates; an Activity does I/O. `LoanApplicationWorkflow.run()`
calls exactly two Activities, one after the other: `fetch_applicant_profile`
and `fetch_credit_score` (`workflows.py:47-58`). Both make **real** outbound
HTTP calls — `fetch_applicant_profile` hits `jsonplaceholder.typicode.com`,
`fetch_credit_score` hits `random.org`'s integer generator (`activities.py`).

## Why this split exists (the determinism constraint)

If a worker process dies mid-workflow, Temporal doesn't resume from a
snapshot — it **replays** the Workflow function from the beginning of its
history, feeding back the recorded results of every Activity call instead of
re-running them. For that replay to reconstruct identical state, the Workflow
function itself must be deterministic: no direct network calls, no raw
`random()`, no reading the wall clock. All of that non-determinism is pushed
into Activities, whose results get recorded in history and replayed as fixed
values, not re-executed.

That's also why `workflows.py` imports `activities.py` inside
`with workflow.unsafe.imports_passed_through():` — the SDK's sandbox flags
`httpx` (used in `activities.py`) as a module with potential non-deterministic
behavior, and this tells it "trust me, the Workflow itself never calls httpx
directly, only through `workflow.execute_activity`."

## Look at

- `activities.py` — `fetch_applicant_profile`, `fetch_credit_score`
- `workflows.py:47-58` — the two sequential `workflow.execute_activity(...)` calls

## Run this

```bash
# server should already be running (temporal server start-dev --ip 0.0.0.0 --ui-port 8080)
uv run python worker.py &
uv run python starter.py --applicant-id 1 --loan-amount 15000
```

You should see `Started workflow: loan-application-1 (run_id=...)`. Open
http://100.74.17.20:8080/namespaces/default/workflows/loan-application-1 (or
`http://localhost:8080/...`) and look at its Event History — you'll see
`ActivityTaskScheduled` / `ActivityTaskCompleted` pairs for
`fetch_applicant_profile` and `fetch_credit_score`, in that order, before the
workflow shows as "Running" (parked, waiting on lesson 2's signal).

## You'll know it clicked when

You can explain why `fetch_credit_score` has to be an Activity rather than
inline code in `run()`, and what would break (specifically, on replay after a
worker restart) if you called `httpx` directly inside the Workflow function
instead.
