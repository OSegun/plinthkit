-- Sample rows for local development and tests only. Synthetic data.
INSERT INTO raw_events (event_id, event_type, occurred_at, payload) VALUES
    ('evt-0001', 'page_view', TIMESTAMP '2026-01-01 09:00:00', '{"page": "/"}'),
    ('evt-0002', 'sign_up',   TIMESTAMP '2026-01-01 09:05:00', '{"plan": "free"}'),
    ('evt-0003', 'page_view', TIMESTAMP '2026-01-02 10:00:00', '{"page": "/pricing"}');
