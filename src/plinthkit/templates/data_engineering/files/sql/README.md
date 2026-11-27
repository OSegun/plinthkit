# SQL

SQL files are kept as plain, reviewed text so they can run in any engine
(PostgreSQL, DuckDB, a cloud warehouse) with small dialect changes.

| Folder | Holds | Example |
|---|---|---|
| `ddl/` | Data Definition Language: statements that create or change tables | `001_create_raw_events.sql` |
| `dml/` | Data Manipulation Language: statements that insert, update or delete rows | `001_insert_sample_events.sql` |
| `transformations/` | `SELECT` statements that build staging, intermediate and mart tables | `stg_events.sql` |
| `analytics/` | Queries for reports and dashboards | `daily_event_counts.sql` |

Files are numbered where order matters (`001_`, `002_`) so they can be run in
sequence. The examples use ANSI SQL (the shared standard) and run unchanged on
DuckDB and PostgreSQL.
