"""Orchestration: extract -> transform -> load (idempotent upsert) -> quality checks -> run log.

Every run is logged in load_runs. On any error the run is marked FAILED with the message
and the database is left exactly as it was before the run (one transaction).
"""

import logging
import sqlite3
import uuid
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

from .quality import run_checks
from .source import SERIES, fetch
from .transform import normalize

log = logging.getLogger("findata")
SQL_DIR = Path(__file__).resolve().parents[2] / "sql"
SOURCE_NAME = "Bank of Canada Valet API"


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript((SQL_DIR / "schema.sql").read_text())
    return conn


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def run(conn: sqlite3.Connection, start_date: str, as_of: date, payload: dict = None, fetcher=fetch) -> dict:
    """Run the pipeline once. Pass `payload` to load a saved response (tests); otherwise fetch live."""
    run_id = f"LOAD-{uuid.uuid4().hex[:10]}"
    series = list(SERIES)
    conn.execute("INSERT INTO load_runs (run_id, started_at, status) VALUES (?, ?, 'RUNNING')", (run_id, _now()))
    conn.commit()
    try:
        if payload is None:
            log.info("fetching %d series from %s", len(series), start_date)
            payload = fetcher(series, start_date)
        rows, rejected = normalize(payload, series)
        incoming_keys = [(r.series_id, r.obs_date) for r in rows]

        with conn:   # one transaction: everything below commits together or not at all
            conn.executemany("INSERT INTO series VALUES (?, ?, ?, ?) ON CONFLICT(series_id) DO NOTHING",
                             [(s, n, u, SOURCE_NAME) for s, (n, u) in SERIES.items()])
            existing = {(r[0], r[1]): r[2] for r in conn.execute("SELECT series_id, obs_date, value FROM observations")}
            inserted = sum(1 for k in set(incoming_keys) if k not in existing)
            updated = sum(1 for r in rows if (r.series_id, r.obs_date) in existing
                          and float(existing[(r.series_id, r.obs_date)]) != r.value)
            conn.executemany(
                """INSERT INTO observations (series_id, obs_date, value, revised, loaded_at, run_id)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(series_id, obs_date) DO UPDATE SET
                     value = excluded.value, revised = excluded.revised,
                     loaded_at = excluded.loaded_at, run_id = excluded.run_id""",
                [(r.series_id, r.obs_date, r.value, int(r.revised), _now(), run_id) for r in rows])
            conn.executemany("INSERT INTO rejected_rows VALUES (?, ?, ?, ?, ?)",
                             [(run_id, x.series_id, x.obs_date, x.raw_value, x.reason) for x in rejected])

            history = defaultdict(list)
            for r in conn.execute("SELECT series_id, obs_date, value FROM observations ORDER BY series_id, obs_date"):
                history[r[0]].append((date.fromisoformat(r[1]), float(r[2])))
            for s in series:
                history.setdefault(s, [])
            checks = run_checks(history, as_of, incoming_keys)
            conn.executemany("INSERT INTO dq_results VALUES (?, ?, ?, ?, ?)",
                             [(run_id, c.series_id, c.check, c.status, c.detail) for c in checks])
            status = "COMPLETED"
            conn.execute("""UPDATE load_runs SET finished_at=?, status=?, rows_received=?, rows_inserted=?,
                            rows_updated=?, rows_rejected=?, message=? WHERE run_id=?""",
                         (_now(), status, len(rows), inserted, updated, len(rejected),
                          f"{sum(c.status == 'FAIL' for c in checks)} FAIL, {sum(c.status == 'WARN' for c in checks)} WARN",
                          run_id))
        log.info("run %s: %d rows, %d new, %d updated, %d rejected", run_id, len(rows), inserted, updated, len(rejected))
        return {"run_id": run_id, "rows": len(rows), "inserted": inserted, "updated": updated,
                "rejected": len(rejected), "checks": checks}
    except Exception as exc:
        conn.execute("UPDATE load_runs SET finished_at=?, status='FAILED', message=? WHERE run_id=?",
                     (_now(), f"{type(exc).__name__}: {exc}", run_id))
        conn.commit()
        log.error("run %s failed: %s", run_id, exc)
        raise
