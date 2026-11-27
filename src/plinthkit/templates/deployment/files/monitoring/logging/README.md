# Logging

The application writes logs to standard error, so standard output stays
clean for command results such as JSON. Container platforms (Docker,
Kubernetes) collect both streams.

* `development`: readable text lines.
* `staging` and `production`: one JSON object per line (`log_format: json`),
  with `timestamp`, `level`, `logger` and `message` fields, ready for a log
  aggregator such as Loki, Elasticsearch or a cloud logging service.

Configuration lives in `configs/logging.yaml` and the `log_level` and
`log_format` settings. Do not log secrets or personal data; use
`ai.guardrails.pii.redact_pii` on free text before logging it.
