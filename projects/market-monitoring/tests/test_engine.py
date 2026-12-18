"""End to end: every injected fault found with the right root cause, nothing extra."""

import json

import pytest

from mktmon.__main__ import build_export, main
from mktmon.engine import connect, load_queries, run_monitoring, run_report
from mktmon.feed import SESSION_MINUTES, SYMBOLS, simulate_session
from mktmon.incidents import build_incidents, sla_summary
from mktmon.rules import check
from mktmon.validate import grade


@pytest.mark.parametrize("seed", [1, 7, 42, 99, 2026, 31337])
def test_every_fault_detected_with_no_false_incidents(seed):
    s = simulate_session(seed)
    incidents = build_incidents(check(s.bars, s.api_errors, SYMBOLS, SESSION_MINUTES), seed)
    g = grade(s.faults, incidents)
    assert g["correctly_detected"] == g["injected_faults"] == len(s.faults)
    assert g["false_incidents"] == 0


def test_outage_is_one_incident_not_one_per_symbol():
    s = simulate_session(42)
    incidents = build_incidents(check(s.bars, s.api_errors, SYMBOLS, SESSION_MINUTES))
    outages = [i for i in incidents if i.root_cause == "SOURCE_OUTAGE"]
    assert len(outages) == 1 and outages[0].symbols == sorted(SYMBOLS)
    assert outages[0].alert_count == len(SYMBOLS) + 1        # 8 gap symptoms + the API error


def test_sla_arithmetic():
    s = simulate_session(7)
    incidents = build_incidents(check(s.bars, s.api_errors, SYMBOLS, SESSION_MINUTES), 7)
    sla = sla_summary(incidents)
    expected = round(sum(i.detected_at - i.start for i in incidents) / len(incidents), 1)
    assert sla["mttd_minutes"] == expected
    assert all(i.resolved_at > i.detected_at >= i.start for i in incidents)


def test_run_is_stored_and_audited():
    conn = connect()
    run_id, _, alerts, incidents = run_monitoring(conn, 42)
    assert conn.execute("SELECT status FROM monitor_runs").fetchone()[0] == "COMPLETED"
    assert conn.execute("SELECT COUNT(*) FROM alerts WHERE incident_id IS NULL").fetchone()[0] == 0
    events = [r[0] for r in conn.execute("SELECT event FROM audit_log ORDER BY rowid")]
    assert events == ["RUN_STARTED", "FEED_LOADED", "RULES_EVALUATED", "INCIDENTS_OPENED", "RUN_COMPLETED"]
    for name in load_queries():
        assert isinstance(run_report(conn, name, run_id), list)


def test_failed_run_is_recorded(monkeypatch):
    import mktmon.engine as eng
    monkeypatch.setattr(eng, "check", lambda *a: (_ for _ in ()).throw(RuntimeError("rule crashed")))
    conn = connect()
    with pytest.raises(RuntimeError):
        eng.run_monitoring(conn, 1)
    assert conn.execute("SELECT status FROM monitor_runs").fetchone()[0] == "FAILED"


def test_export_reproducible_and_labelled(tmp_path):
    assert build_export(42)["reports"] == build_export(42)["reports"]
    main(["export", str(tmp_path / "x.json")])
    data = json.loads((tmp_path / "x.json").read_text())
    assert data["meta"]["data_source"] == "SIMULATED"
    assert data["validation"]["false_incidents"] == 0
