# Tracing

Tracing records the path of one request through every step (API call,
retrieval, model call, database query) with timings, which shows where time
and errors come from.

No tracing library is installed by default. When needed, the usual choice is
OpenTelemetry (a vendor-neutral standard):

1. Add `opentelemetry-sdk` and an exporter for the chosen backend.
2. Initialise the tracer at start-up in `main.py`.
3. Wrap LLM calls and pipeline steps in spans; record model name, token
   counts and latency in `ai.observability`.

Record the choice of backend as an ADR in `docs/decisions/`.
