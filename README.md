# temporal-learning

Hands-on Temporal workflow orchestration lessons.

## Local dev server

Temporal CLI's built-in dev server (single binary, sqlite persistence, includes the Web UI):

```
temporal server start-dev \
  --ip 0.0.0.0 \
  --port 7233 \
  --ui-port 8080 \
  --db-filename data/temporal.db
```

- gRPC frontend: `7233`
- Web UI: `8080`

Bound to `0.0.0.0` so it's reachable over Tailscale, not just localhost.

## Access

- Local: http://localhost:8080
- Over Tailscale: http://100.74.17.20:8080 (this machine's tailnet IP, `chi-legon`)

## Example: loan application workflow

A banking-style example (Python SDK) demonstrating: two sequential API-call
Activities, a Signal-based pause for human input, then branching + fan-out.
See `lessons/` for the full walkthrough.

```bash
uv sync                                            # install deps (temporalio, httpx)
uv run python worker.py &                          # start the worker
uv run python starter.py --applicant-id 1 --loan-amount 15000
uv run python decide.py loan-application-1          # queries status, then prompts for a decision
# or non-interactively:
uv run python decide.py loan-application-1 approve  # approve | reject | escalate
```

- `activities.py` — real HTTP calls (jsonplaceholder.typicode.com for
  applicant profile, random.org for a stand-in credit score) plus the
  post-decision side-effect activities (open account, send email, etc).
- `workflows.py` — `LoanApplicationWorkflow`: fetch profile → fetch credit
  score → wait for a `submit_decision` signal → branch (approve/reject/escalate)
  → on approve, fan out three activities concurrently via `asyncio.gather`.
- `worker.py` / `starter.py` / `decide.py` — run the worker, start a workflow,
  and query/signal a running one.

## Lessons

See `lessons/README.md` for the full index, covering this example concept by
concept: Workflows/Activities, Signals, branching + fan-out.
