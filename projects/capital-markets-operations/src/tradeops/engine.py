"""The end-to-end reconciliation run.

    load data -> data-quality checks -> matching -> settlement status -> store -> report

Each step writes an audit event, so anyone can see what happened in a run and
in what order. If any step raises an error the run is marked FAILED in the
database instead of silently stopping halfway.
"""

import uuid
from dataclasses import dataclass, field
from datetime import date

from . import store
from .matching import business_days_between, match
from .quality import check_trades, quarantined_ids
from .settlement import settlement_statuses
from .simulate import simulate_day


@dataclass
class RunOutcome:
    run_id: str
    as_of: date
    results: list = field(default_factory=list)
    dq_issues: list = field(default_factory=list)
    settlements: list = field(default_factory=list)


def run_reconciliation(conn, day) -> RunOutcome:
    """Reconcile one SimulatedDay and persist everything under a new run_id."""
    run_id = f"RUN-{day.as_of.isoformat()}-{uuid.uuid4().hex[:8]}"
    conn.execute(
        "INSERT INTO recon_runs (run_id, as_of_date, started_at, status, data_source) VALUES (?, ?, ?, ?, ?)",
        (run_id, day.as_of.isoformat(), store.now_utc(), "RUNNING", "SIMULATED"),
    )
    store.audit(conn, run_id, "RUN_STARTED", f"as_of={day.as_of}")
    try:
        store.insert_rows(conn, "instruments", run_id, day.instruments)
        n_t = store.insert_rows(conn, "trades", run_id, day.trades)
        n_c = store.insert_rows(conn, "confirmations", run_id, day.confirmations)
        store.audit(conn, run_id, "DATA_LOADED", f"trades={n_t} confirmations={n_c} custody={len(day.custody)}")

        issues = check_trades(day.trades, day.instruments)
        quarantine = quarantined_ids(issues)
        store.insert_rows(conn, "dq_issues", run_id, issues)
        store.audit(conn, run_id, "DQ_CHECKED", f"issues={len(issues)} quarantined_trades={len(quarantine)}")

        asset_class_by_isin = {i.isin: i.asset_class for i in day.instruments}
        results = match(day.trades, day.confirmations, quarantine, asset_class_by_isin)
        rows = []
        for r in results:
            age = business_days_between(r.trade_date, day.as_of) if r.trade_date else 0
            rows.append(_ResultRow(**{**r.__dict__, "age_business_days": age}))
        store.insert_rows(conn, "recon_results", run_id, rows)
        breaks = sum(1 for r in results if r.status == "BREAK")
        store.audit(conn, run_id, "MATCHING_COMPLETED", f"items={len(results)} breaks={breaks}")

        settlements = settlement_statuses(day.trades, day.custody, day.as_of, quarantine)
        store.insert_rows(conn, "settlement_status", run_id, settlements)
        fails = sum(1 for s in settlements if s.status == "FAILED")
        store.audit(conn, run_id, "SETTLEMENT_CHECKED", f"trades={len(settlements)} fails={fails}")

        conn.execute("UPDATE recon_runs SET status = 'COMPLETED', finished_at = ? WHERE run_id = ?",
                     (store.now_utc(), run_id))
        store.audit(conn, run_id, "RUN_COMPLETED", "ok")
        conn.commit()
        return RunOutcome(run_id, day.as_of, results, issues, settlements)
    except Exception as exc:  # record the failure, then re-raise so the caller sees it
        conn.rollback()
        conn.execute(
            "INSERT OR REPLACE INTO recon_runs (run_id, as_of_date, started_at, finished_at, status, data_source) "
            "VALUES (?, ?, ?, ?, 'FAILED', 'SIMULATED')",
            (run_id, day.as_of.isoformat(), store.now_utc(), store.now_utc()),
        )
        store.audit(conn, run_id, "RUN_FAILED", f"{type(exc).__name__}: {exc}")
        conn.commit()
        raise


@dataclass
class _ResultRow:
    """recon_results row: a ReconResult plus its age."""

    status: str
    category: str
    trade_id: object
    confirm_id: object
    method: str
    mismatched_fields: list
    asset_class: str
    counterparty: str
    currency: str
    net_amount: float
    amount_difference: float
    trade_date: object
    severity: str
    age_business_days: int


def run_simulated(db_path: str = ":memory:", as_of: date = date(2026, 12, 15),
                  n_trades: int = 400, seed: int = 42):
    """Convenience: simulate a day and reconcile it. Returns (connection, outcome)."""
    conn = store.connect(db_path)
    outcome = run_reconciliation(conn, simulate_day(as_of, n_trades, seed))
    return conn, outcome
