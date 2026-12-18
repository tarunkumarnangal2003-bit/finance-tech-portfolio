-- Trade operations database schema.
-- Written in plain SQL that runs on both SQLite (used for local runs and tests)
-- and PostgreSQL (the target for a hosted version). Dates are ISO-8601 text
-- (YYYY-MM-DD), which sorts and compares correctly in both databases.
-- Every operational table carries run_id so each reconciliation run is traceable.

CREATE TABLE IF NOT EXISTS recon_runs (
    run_id        TEXT PRIMARY KEY,
    as_of_date    TEXT NOT NULL,
    started_at    TEXT NOT NULL,
    finished_at   TEXT,
    status        TEXT NOT NULL,              -- RUNNING | COMPLETED | FAILED
    data_source   TEXT NOT NULL               -- always 'SIMULATED' in this project
);

CREATE TABLE IF NOT EXISTS instruments (
    run_id        TEXT NOT NULL REFERENCES recon_runs(run_id),
    isin          TEXT NOT NULL,
    name          TEXT NOT NULL,
    asset_class   TEXT NOT NULL,
    currency      TEXT NOT NULL,
    multiplier    INTEGER NOT NULL,
    coupon_rate   NUMERIC,
    maturity      TEXT,
    day_count     TEXT,
    PRIMARY KEY (run_id, isin)
);

CREATE TABLE IF NOT EXISTS trades (
    run_id           TEXT NOT NULL REFERENCES recon_runs(run_id),
    trade_id         TEXT NOT NULL,
    trade_date       TEXT NOT NULL,
    settle_date      TEXT NOT NULL,
    isin             TEXT NOT NULL,
    asset_class      TEXT NOT NULL,
    side             TEXT NOT NULL,
    quantity         NUMERIC NOT NULL,
    price            NUMERIC NOT NULL,
    currency         TEXT NOT NULL,
    counterparty     TEXT NOT NULL,
    account          TEXT NOT NULL,
    accrued_interest NUMERIC NOT NULL,
    net_amount       NUMERIC NOT NULL,
    PRIMARY KEY (run_id, trade_id)
);

CREATE TABLE IF NOT EXISTS confirmations (
    run_id        TEXT NOT NULL REFERENCES recon_runs(run_id),
    confirm_id    TEXT NOT NULL,
    our_ref       TEXT,
    trade_date    TEXT NOT NULL,
    settle_date   TEXT NOT NULL,
    isin          TEXT NOT NULL,
    side          TEXT NOT NULL,
    quantity      NUMERIC NOT NULL,
    price         NUMERIC NOT NULL,
    currency      TEXT NOT NULL,
    counterparty  TEXT NOT NULL,
    account       TEXT NOT NULL,
    net_amount    NUMERIC NOT NULL,
    PRIMARY KEY (run_id, confirm_id)
);

CREATE TABLE IF NOT EXISTS dq_issues (
    run_id     TEXT NOT NULL REFERENCES recon_runs(run_id),
    trade_id   TEXT NOT NULL,
    rule       TEXT NOT NULL,
    detail     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recon_results (
    run_id             TEXT NOT NULL REFERENCES recon_runs(run_id),
    status             TEXT NOT NULL,          -- MATCHED | BREAK
    category           TEXT NOT NULL,
    trade_id           TEXT,
    confirm_id         TEXT,
    method             TEXT,
    mismatched_fields  TEXT,                   -- comma-separated
    asset_class        TEXT,
    counterparty       TEXT,
    currency           TEXT,
    net_amount         NUMERIC,
    amount_difference  NUMERIC,
    trade_date         TEXT,
    age_business_days  INTEGER,
    severity           TEXT
);

CREATE TABLE IF NOT EXISTS settlement_status (
    run_id        TEXT NOT NULL REFERENCES recon_runs(run_id),
    trade_id      TEXT NOT NULL,
    settle_date   TEXT NOT NULL,
    status        TEXT NOT NULL,               -- PENDING | SETTLED | FAILED | NO_CUSTODY_RECORD
    fail_reason   TEXT,
    days_overdue  INTEGER NOT NULL,
    asset_class   TEXT NOT NULL,
    net_amount    NUMERIC NOT NULL,
    currency      TEXT NOT NULL
);

-- Append-only record of what the system did and when. Rows are never updated.
CREATE TABLE IF NOT EXISTS audit_log (
    run_id      TEXT NOT NULL,
    logged_at   TEXT NOT NULL,
    event       TEXT NOT NULL,
    detail      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_results_category ON recon_results (run_id, category);
CREATE INDEX IF NOT EXISTS ix_settlement_status ON settlement_status (run_id, status);
