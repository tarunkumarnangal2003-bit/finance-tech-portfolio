-- Financial data store. Portable SQLite / PostgreSQL.
CREATE TABLE IF NOT EXISTS series (
    series_id   TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    unit        TEXT NOT NULL,
    source      TEXT NOT NULL
);
-- One row per series per date. The primary key makes loads idempotent:
-- re-loading the same day updates the row instead of duplicating it.
CREATE TABLE IF NOT EXISTS observations (
    series_id   TEXT NOT NULL REFERENCES series(series_id),
    obs_date    TEXT NOT NULL,
    value       NUMERIC NOT NULL,
    revised     INTEGER NOT NULL DEFAULT 0,
    loaded_at   TEXT NOT NULL,
    run_id      TEXT NOT NULL,
    PRIMARY KEY (series_id, obs_date)
);
CREATE TABLE IF NOT EXISTS load_runs (
    run_id       TEXT PRIMARY KEY,
    started_at   TEXT NOT NULL,
    finished_at  TEXT,
    status       TEXT NOT NULL,        -- RUNNING | COMPLETED | FAILED
    rows_received INTEGER,
    rows_inserted INTEGER,
    rows_updated  INTEGER,
    rows_rejected INTEGER,
    message      TEXT
);
CREATE TABLE IF NOT EXISTS rejected_rows (
    run_id TEXT NOT NULL, series_id TEXT, obs_date TEXT, raw_value TEXT, reason TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dq_results (
    run_id TEXT NOT NULL, series_id TEXT NOT NULL, check_name TEXT NOT NULL, status TEXT NOT NULL, detail TEXT NOT NULL
);
