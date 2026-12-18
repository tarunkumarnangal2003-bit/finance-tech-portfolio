-- Market-data monitoring schema. Portable SQLite / PostgreSQL. All data SIMULATED.
CREATE TABLE IF NOT EXISTS monitor_runs (
    run_id       TEXT PRIMARY KEY,
    seed         INTEGER NOT NULL,
    started_at   TEXT NOT NULL,
    status       TEXT NOT NULL,          -- RUNNING | COMPLETED | FAILED
    bars_checked INTEGER,
    data_source  TEXT NOT NULL           -- 'SIMULATED'
);
CREATE TABLE IF NOT EXISTS alerts (
    run_id      TEXT NOT NULL REFERENCES monitor_runs(run_id),
    rule        TEXT NOT NULL,
    symbol      TEXT NOT NULL,
    start_min   INTEGER NOT NULL,
    end_min     INTEGER NOT NULL,
    detected_at INTEGER NOT NULL,
    incident_id TEXT
);
CREATE TABLE IF NOT EXISTS incidents (
    run_id      TEXT NOT NULL REFERENCES monitor_runs(run_id),
    incident_id TEXT NOT NULL,
    root_cause  TEXT NOT NULL,
    severity    TEXT NOT NULL,
    symbols     TEXT NOT NULL,           -- comma-separated
    start_min   INTEGER NOT NULL,
    end_min     INTEGER NOT NULL,
    detected_at INTEGER NOT NULL,
    resolved_at INTEGER NOT NULL,
    alert_count INTEGER NOT NULL,
    PRIMARY KEY (run_id, incident_id)
);
CREATE TABLE IF NOT EXISTS audit_log (
    run_id TEXT NOT NULL, logged_at TEXT NOT NULL, event TEXT NOT NULL, detail TEXT NOT NULL
);
