"""Turn alerts into incidents with a root cause, severity and service-level metrics.

Why group: during a vendor outage every symbol stops updating, so the gap rule
fires once per symbol. A support analyst should see ONE incident ("source
outage") with eight symptoms, not eight unrelated tickets.

Service-level metrics (all in minutes):
    time to detect  (TTD)  = first alert time  - fault start
    time to resolve (TTR)  = resolution time   - first alert time
MTTD and MTTR are the averages across incidents. Resolution times are
simulated (a fixed handling time per root cause plus a little noise), because
there is no real support team behind a simulation. They are labelled that way.
"""

import random
from dataclasses import dataclass, field

ROOT_CAUSE = {
    "GAP": "FEED_GAP", "STALE": "STALE_FEED", "SPIKE": "BAD_TICK",
    "DUPLICATE": "DUPLICATE_DATA", "LATE": "LATENCY", "API_ERROR": "SOURCE_OUTAGE",
}
SEVERITY = {
    "SOURCE_OUTAGE": "HIGH", "STALE_FEED": "HIGH", "BAD_TICK": "HIGH",
    "FEED_GAP": "MEDIUM", "LATENCY": "MEDIUM", "DUPLICATE_DATA": "LOW",
}
# Why these severities: a stale or bad price is WRONG data that pricing and risk systems
# will silently use; a gap or delay is MISSING data that users notice. Wrong is worse.
HANDLING_MINUTES = {
    "SOURCE_OUTAGE": 25, "STALE_FEED": 15, "BAD_TICK": 10,
    "FEED_GAP": 12, "LATENCY": 20, "DUPLICATE_DATA": 30,
}


@dataclass
class Incident:
    incident_id: str
    root_cause: str
    severity: str
    symbols: list
    start: int
    end: int
    detected_at: int
    resolved_at: int
    alert_count: int
    alerts: list = field(default_factory=list)


def build_incidents(alerts: list, seed: int = 42) -> list:
    rng = random.Random(seed + 1)
    incidents = []
    outages = [a for a in alerts if a.rule == "API_ERROR"]
    absorbed = set()

    # 1) Source outages absorb every gap alert that overlaps the outage window.
    for o in outages:
        symptoms = [a for a in alerts if a.rule == "GAP" and a.start <= o.end and a.end >= o.start]
        absorbed.update(id(a) for a in symptoms)
        incidents.append(_make("SOURCE_OUTAGE", [o, *symptoms], rng))

    # 2) Every other alert is its own incident.
    for a in alerts:
        if a.rule == "API_ERROR" or id(a) in absorbed:
            continue
        incidents.append(_make(ROOT_CAUSE[a.rule], [a], rng))

    incidents.sort(key=lambda i: (i.detected_at, i.root_cause))
    for n, inc in enumerate(incidents, start=1):
        inc.incident_id = f"INC-{n:04d}"
    return incidents


def _make(cause: str, alerts: list, rng: random.Random) -> Incident:
    start = min(a.start for a in alerts)
    detected = min(a.detected_at for a in alerts)
    symbols = sorted({a.symbol for a in alerts if a.symbol != "*"}) or ["*"]
    resolved = max(max(a.end for a in alerts), detected) + HANDLING_MINUTES[cause] + rng.randint(0, 6)
    return Incident("", cause, SEVERITY[cause], symbols, start, max(a.end for a in alerts),
                    detected, resolved, len(alerts), alerts)


def sla_summary(incidents: list) -> dict:
    """Average time to detect and resolve, overall and by root cause."""
    def avg(xs):
        return round(sum(xs) / len(xs), 1) if xs else 0.0
    by_cause = {}
    for inc in incidents:
        by_cause.setdefault(inc.root_cause, []).append(inc)
    return {
        "incidents": len(incidents),
        "mttd_minutes": avg([i.detected_at - i.start for i in incidents]),
        "mttr_minutes": avg([i.resolved_at - i.detected_at for i in incidents]),
        "by_root_cause": {
            c: {"incidents": len(v), "severity": SEVERITY[c],
                "mttd_minutes": avg([i.detected_at - i.start for i in v]),
                "mttr_minutes": avg([i.resolved_at - i.detected_at for i in v])}
            for c, v in sorted(by_cause.items())
        },
    }
