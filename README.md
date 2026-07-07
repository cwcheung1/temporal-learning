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

## Lessons

See `lessons/` (added as concepts are covered).
