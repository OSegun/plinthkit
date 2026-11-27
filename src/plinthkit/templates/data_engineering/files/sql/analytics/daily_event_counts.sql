-- Events per type per day, for dashboards and monitoring.
SELECT
    CAST(occurred_at AS DATE) AS event_date,
    LOWER(TRIM(event_type))   AS event_type,
    COUNT(*)                  AS events
FROM raw_events
GROUP BY CAST(occurred_at AS DATE), LOWER(TRIM(event_type))
ORDER BY event_date, event_type;
