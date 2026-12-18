"""Grade detected incidents against the simulator's answer key."""

FAULT_TO_CAUSE = {"GAP": "FEED_GAP", "STALE": "STALE_FEED", "SPIKE": "BAD_TICK",
                  "DUPLICATE": "DUPLICATE_DATA", "LATE": "LATENCY", "OUTAGE": "SOURCE_OUTAGE"}


def grade(faults: list, incidents: list) -> dict:
    """A fault counts as detected when an incident has the right root cause, covers the
    fault's symbol (or every symbol for an outage) and overlaps its time window."""
    used, hits = set(), 0
    for f in faults:
        for inc in incidents:
            if inc.incident_id in used or inc.root_cause != FAULT_TO_CAUSE[f.kind]:
                continue
            symbol_ok = f.symbol == "*" or f.symbol in inc.symbols
            if symbol_ok and inc.start <= f.end and inc.end >= f.start:
                used.add(inc.incident_id)
                hits += 1
                break
    return {"injected_faults": len(faults), "correctly_detected": hits,
            "false_incidents": len(incidents) - len(used)}
