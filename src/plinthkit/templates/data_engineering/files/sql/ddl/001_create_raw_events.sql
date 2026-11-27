-- Raw events as they arrive from source systems, unchanged.
CREATE TABLE IF NOT EXISTS raw_events (
    event_id    VARCHAR(64)  NOT NULL PRIMARY KEY,
    event_type  VARCHAR(100) NOT NULL,
    occurred_at TIMESTAMP    NOT NULL,
    payload     TEXT,
    loaded_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
