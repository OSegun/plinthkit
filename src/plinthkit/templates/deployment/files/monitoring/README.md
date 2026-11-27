# Monitoring

| Folder | Covers |
|---|---|
| `metrics/` | Prometheus scrape configuration and alert rules for the `/metrics` endpoint |
| `logging/` | Log format and collection |
| `tracing/` | Request tracing (optional, OpenTelemetry) |

Run the application with Prometheus locally:

```bash
docker compose --profile monitoring up --build
```

Then open http://localhost:9090, and search for `app_requests_total` or
`app_uptime_seconds`. Alert responses are described in
`docs/deployment/runbook.md`.
