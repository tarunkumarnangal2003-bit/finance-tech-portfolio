"""Export one reconciliation run as JSON for the portfolio website.

The website never invents numbers: every figure on the Project 1 page is read
from the file this module writes, which comes from a real run of the engine on
SIMULATED data. Re-running with the same seed reproduces the same file.
"""

import json
from collections import Counter
from datetime import date
from pathlib import Path

from . import __version__, store
from .engine import run_simulated
from .simulate import SETTLEMENT_FAIL_RATE

SHOULD_STILL_MATCH = {"MISSING_REFERENCE", "PRICE_WITHIN_TOLERANCE"}


def build_summary(conn, outcome, day, seed: int, n_trades: int) -> dict:
    """Collect headline metrics, report tables and the validation result for one run."""
    rid = outcome.run_id
    results = outcome.results
    breaks = [r for r in results if r.status == "BREAK"]

    # Validation against the simulator's answer key (same logic as the test suite).
    expected = {k: v for k, v in day.injected_breaks.items() if v not in SHOULD_STILL_MATCH}
    found = {}
    for r in breaks:
        if r.category == "BLOCKED_BY_DATA_QUALITY":
            continue
        key = r.confirm_id if r.category in ("DUPLICATE_CONFIRMATION", "MISSING_INTERNAL") else r.trade_id
        found[key] = r.category
    true_pos = sum(1 for k, v in expected.items() if found.get(k) == v)

    example_breaks = sorted(
        (r for r in breaks if r.category not in ("BLOCKED_BY_DATA_QUALITY",)),
        key=lambda r: (r.severity != "HIGH", -abs(r.net_amount)),
    )[:8]

    return {
        "meta": {
            "data_source": "SIMULATED",
            "disclaimer": "All trades, counterparties, securities and prices are simulated. "
                          "This is a portfolio project, not a production system of any institution.",
            "engine_version": __version__,
            "as_of": day.as_of.isoformat(),
            "seed": seed,
            "n_trades_booked": n_trades,
            "run_id": rid,
            "simulated_settlement_fail_rate": SETTLEMENT_FAIL_RATE,
        },
        "headline": {
            "trades": len(day.trades),
            "confirmations": len(day.confirmations),
            "items_reconciled": len(results),
            "matched": sum(1 for r in results if r.status == "MATCHED"),
            "breaks": len(breaks),
            "high_severity_breaks": sum(1 for r in breaks if r.severity == "HIGH"),
            "dq_issues": len(outcome.dq_issues),
            "quarantined_trades": len({i.trade_id for i in outcome.dq_issues}),
            "secondary_matches": sum(1 for r in results if r.method == "SECONDARY"),
        },
        "validation": {
            "injected_breaks": len(expected),
            "correctly_identified": true_pos,
            "false_positives": sum(1 for k in found if k not in expected),
            "injected_dq_issues": len(day.injected_dq),
            "dq_issues_caught": len({(i.trade_id, i.rule) for i in outcome.dq_issues}
                                    & set(day.injected_dq.items())),
        },
        "reports": {name: store.run_report(conn, name, rid) for name in store.load_queries()},
        "breaks_by_asset_class": dict(Counter(r.asset_class for r in breaks)),
        "example_breaks": [
            {
                "category": r.category, "severity": r.severity, "trade_id": r.trade_id,
                "confirm_id": r.confirm_id, "asset_class": r.asset_class,
                "counterparty": r.counterparty, "currency": r.currency,
                "net_amount": r.net_amount, "amount_difference": r.amount_difference,
                "fields": r.mismatched_fields,
            }
            for r in example_breaks
        ],
        "audit_log": [
            dict(row) for row in conn.execute(
                "SELECT event, detail FROM audit_log WHERE run_id = ? ORDER BY rowid", (rid,))
        ],
    }


def export(path: Path, as_of: date = date(2026, 12, 15), n_trades: int = 400, seed: int = 42) -> dict:
    from .simulate import simulate_day

    conn, outcome = run_simulated(":memory:", as_of, n_trades, seed)
    day = simulate_day(as_of, n_trades, seed)        # same seed -> same answer key
    summary = build_summary(conn, outcome, day, seed, n_trades)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(summary, indent=2, default=str))
    return summary
