"""End-to-end tests: the engine must find exactly the problems the simulator injected.

This is the core validation of a reconciliation engine. Because the simulator
records every break it plants, we have an answer key to grade the engine against.
"""

from collections import Counter
from datetime import date

import pytest

from tradeops import store
from tradeops.engine import run_reconciliation, run_simulated
from tradeops.quality import check_trades
from tradeops.simulate import simulate_day

SHOULD_STILL_MATCH = {"MISSING_REFERENCE", "PRICE_WITHIN_TOLERANCE"}


@pytest.fixture(scope="module", params=[42, 7, 2026])
def run(request):
    day = simulate_day(date(2026, 12, 15), n_trades=400, seed=request.param)
    conn = store.connect(":memory:")
    outcome = run_reconciliation(conn, day)
    return day, conn, outcome


def _found_breaks(outcome):
    found = {}
    for r in outcome.results:
        if r.status != "BREAK" or r.category == "BLOCKED_BY_DATA_QUALITY":
            continue
        key = r.confirm_id if r.category in ("DUPLICATE_CONFIRMATION", "MISSING_INTERNAL") else r.trade_id
        found[key] = r.category
    return found


def test_every_injected_break_is_found_with_the_right_category(run):
    day, _, outcome = run
    expected = {k: v for k, v in day.injected_breaks.items() if v not in SHOULD_STILL_MATCH}
    assert _found_breaks(outcome) == expected


def test_tolerance_and_missing_reference_cases_still_match(run):
    day, _, outcome = run
    status_by_trade = {r.trade_id: r.status for r in outcome.results if r.trade_id}
    for trade_id, kind in day.injected_breaks.items():
        if kind in SHOULD_STILL_MATCH:
            assert status_by_trade[trade_id] == "MATCHED", (trade_id, kind)


def test_every_injected_data_quality_issue_is_caught(run):
    day, _, outcome = run
    caught = {(i.trade_id, i.rule) for i in outcome.dq_issues}
    assert set(day.injected_dq.items()) <= caught
    assert {i.trade_id for i in outcome.dq_issues} == set(day.injected_dq)


def test_every_item_is_accounted_for(run):
    """Each clean trade and each confirmation appears in at least one result row."""
    day, _, outcome = run
    trade_ids = {r.trade_id for r in outcome.results if r.trade_id}
    confirm_ids = {r.confirm_id for r in outcome.results if r.confirm_id}
    assert {t.trade_id for t in day.trades if t.trade_id not in day.injected_dq} <= trade_ids
    assert {c.confirm_id for c in day.confirmations} == confirm_ids


def test_run_is_recorded_and_audited_in_order(run):
    _, conn, outcome = run
    status = conn.execute("SELECT status, data_source FROM recon_runs WHERE run_id = ?",
                          (outcome.run_id,)).fetchone()
    assert tuple(status) == ("COMPLETED", "SIMULATED")
    events = [r["event"] for r in conn.execute(
        "SELECT event FROM audit_log WHERE run_id = ? ORDER BY rowid", (outcome.run_id,))]
    assert events == ["RUN_STARTED", "DATA_LOADED", "DQ_CHECKED", "MATCHING_COMPLETED",
                      "SETTLEMENT_CHECKED", "RUN_COMPLETED"]


def test_every_report_query_runs(run):
    _, conn, outcome = run
    for name in store.load_queries():
        assert isinstance(store.run_report(conn, name, outcome.run_id), list)


def test_settlement_statuses_are_consistent(run):
    day, _, outcome = run
    for s in outcome.settlements:
        if s.status == "PENDING":
            assert s.settle_date > day.as_of
        if s.status == "FAILED":
            assert s.days_overdue >= 0 and s.fail_reason


def test_same_seed_gives_same_data():
    a, b = simulate_day(seed=11), simulate_day(seed=11)
    assert [t.to_dict() for t in a.trades] == [t.to_dict() for t in b.trades]


def test_failed_run_is_marked_failed_not_left_running():
    conn = store.connect(":memory:")
    day = simulate_day(n_trades=20, seed=1)
    day.trades.append(day.trades[0])          # duplicate primary key -> insert fails
    with pytest.raises(Exception):
        run_reconciliation(conn, day)
    row = conn.execute("SELECT status FROM recon_runs").fetchone()
    assert row["status"] == "FAILED"
    assert conn.execute("SELECT COUNT(*) FROM audit_log WHERE event = 'RUN_FAILED'").fetchone()[0] == 1


def test_quality_rules_on_a_clean_day_find_nothing():
    day = simulate_day(n_trades=50, seed=3)
    clean = [t for t in day.trades if t.trade_id not in day.injected_dq]
    assert check_trades(clean, day.instruments) == []


def test_convenience_runner():
    conn, outcome = run_simulated(n_trades=60, seed=5)
    assert Counter(r.status for r in outcome.results)["MATCHED"] > 0
