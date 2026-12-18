"""Database access: create the schema, save a run, write audit events, run reports.

Uses Python's built-in sqlite3 module, so the project runs with no database
server. The SQL is kept in sql/*.sql files (not buried in Python strings) so it
can be read, reviewed and moved to PostgreSQL later.
"""

import sqlite3
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def _iso(value):
    """sqlite3 stores dates as ISO text; convert date objects and lists on the way in."""
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, list):
        return ",".join(value)
    return value


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((SQL_DIR / "schema.sql").read_text())
    return conn


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def audit(conn: sqlite3.Connection, run_id: str, event: str, detail: str) -> None:
    """Append one audit event. The audit log is insert-only by design."""
    conn.execute("INSERT INTO audit_log (run_id, logged_at, event, detail) VALUES (?, ?, ?, ?)",
                 (run_id, now_utc(), event, detail))


def insert_rows(conn: sqlite3.Connection, table: str, run_id: str, rows: list) -> int:
    """Insert dataclass rows into `table`, adding run_id. Returns rows written."""
    if not rows:
        return 0
    records = [{"run_id": run_id, **{k: _iso(v) for k, v in asdict(r).items()}} for r in rows]
    cols = list(records[0].keys())
    sql = f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(':' + c for c in cols)})"
    conn.executemany(sql, records)
    return len(records)


def load_queries() -> dict:
    """Parse sql/reports.sql into {name: sql_text} using '-- name:' markers."""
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


def run_report(conn: sqlite3.Connection, name: str, run_id: str) -> list:
    sql = load_queries()[name]
    return [dict(row) for row in conn.execute(sql, {"run_id": run_id}).fetchall()]
