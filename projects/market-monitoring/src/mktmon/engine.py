"""One monitoring run: simulate feed -> rules -> incidents -> database -> audit log.

Mirrors Project 1: every run has an id, every step is audited, failures are recorded.
"""

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .feed import SESSION_MINUTES, SYMBOLS, simulate_session
from .incidents import build_incidents
from .rules import check

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript((SQL_DIR / "schema.sql").read_text())
    return conn


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _audit(conn, run_id, event, detail):
    conn.execute("INSERT INTO audit_log VALUES (?, ?, ?, ?)", (run_id, _now(), event, detail))


def run_monitoring(conn: sqlite3.Connection, seed: int = 42):
    """Returns (run_id, session, alerts, incidents)."""
    run_id = f"MON-{seed}-{uuid.uuid4().hex[:8]}"
    conn.execute("INSERT INTO monitor_runs VALUES (?, ?, ?, 'RUNNING', NULL, 'SIMULATED')", (run_id, seed, _now()))
    _audit(conn, run_id, "RUN_STARTED", f"seed={seed}")
    try:
        session = simulate_session(seed)
        _audit(conn, run_id, "FEED_LOADED", f"bars={len(session.bars)} api_error_minutes={len(session.api_errors)}")
        alerts = check(session.bars, session.api_errors, SYMBOLS, SESSION_MINUTES)
        _audit(conn, run_id, "RULES_EVALUATED", f"alerts={len(alerts)}")
        incidents = build_incidents(alerts, seed)
        owner = {id(a): inc.incident_id for inc in incidents for a in inc.alerts}
        conn.executemany("INSERT INTO alerts VALUES (?, ?, ?, ?, ?, ?, ?)",
                         [(run_id, a.rule, a.symbol, a.start, a.end, a.detected_at, owner.get(id(a))) for a in alerts])
        conn.executemany("INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         [(run_id, i.incident_id, i.root_cause, i.severity, ",".join(i.symbols), i.start, i.end,
                           i.detected_at, i.resolved_at, i.alert_count) for i in incidents])
        _audit(conn, run_id, "INCIDENTS_OPENED", f"incidents={len(incidents)}")
        conn.execute("UPDATE monitor_runs SET status='COMPLETED', bars_checked=? WHERE run_id=?", (len(session.bars), run_id))
        _audit(conn, run_id, "RUN_COMPLETED", "ok")
        conn.commit()
        return run_id, session, alerts, incidents
    except Exception as exc:
        conn.rollback()
        conn.execute("INSERT OR REPLACE INTO monitor_runs VALUES (?, ?, ?, 'FAILED', NULL, 'SIMULATED')", (run_id, seed, _now()))
        _audit(conn, run_id, "RUN_FAILED", f"{type(exc).__name__}: {exc}")
        conn.commit()
        raise


def load_queries() -> dict:
    queries, name, lines = {}, None, []
    for line in (SQL_DIR / "reports.sql").read_text().splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(lines).strip()
            name, lines = line.split(":", 1)[1].strip(), []
        elif name and not line.startswith("--"):
            lines.append(line)
    if name:
        queries[name] = "\n".join(lines).strip()
    return queries


def run_report(conn, name: str, run_id: str) -> list:
    return [dict(r) for r in conn.execute(load_queries()[name], {"run_id": run_id}).fetchall()]
