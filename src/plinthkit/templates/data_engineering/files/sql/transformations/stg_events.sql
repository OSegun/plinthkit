-- Staging layer: one cleaned row per raw event, with consistent names and types.
SELECT
    event_id,
    LOWER(TRIM(event_type))      AS event_type,
    occurred_at,
    CAST(occurred_at AS DATE)    AS event_date,
    payload
FROM raw_events
WHERE event_id IS NOT NULL;
