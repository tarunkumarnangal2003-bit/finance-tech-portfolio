"""Data-quality checks on the stored history of each series.

Every check returns PASS, WARN or FAIL with a short explanation, so the report reads
like a support runbook rather than a stack trace.

| Check       | What it catches                                        | Level |
|-------------|--------------------------------------------------------|-------|
| range       | value outside a plausible band for that series         | FAIL  |
| duplicates  | the same (series, date) twice in a payload             | FAIL  |
| freshness   | latest observation older than allowed                  | WARN  |
| gaps        | more weekdays missing in a row than holidays explain   | WARN  |
| jumps       | one-day change far larger than normal for the series   | WARN  |

Plausible bands are deliberately wide: they catch unit errors (1447.0 instead of 1.447),
not market moves.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

RANGES = {
    "FXUSDCAD": (0.8, 2.5), "FXEURCAD": (0.8, 2.5), "FXGBPCAD": (1.0, 3.0),
    "V39079": (0.0, 20.0), "BD.CDN.2YR.DQ.YLD": (-1.0, 20.0), "BD.CDN.10YR.DQ.YLD": (-1.0, 20.0),
}
# Largest believable one-day move: 3% for FX (relative), 0.50 points for rates (absolute).
JUMP_LIMIT = {"FX": ("relative", 0.03), "RATE": ("absolute", 0.50)}
MAX_GAP_WEEKDAYS = 3          # long weekends + holidays rarely remove more than 2 weekdays in a row
MAX_STALENESS_DAYS = 5        # calendar days


@dataclass
class Check:
    series_id: str
    check: str
    status: str        # PASS | WARN | FAIL
    detail: str


def _kind(series_id: str) -> str:
    return "FX" if series_id.startswith("FX") else "RATE"


def _weekdays_between(a: date, b: date) -> int:
    """Weekdays strictly between a and b."""
    n, d = 0, a + timedelta(days=1)
    while d < b:
        n += d.weekday() < 5
        d += timedelta(days=1)
    return n


def run_checks(history: dict, as_of: date, incoming_keys: list) -> list:
    """history: series_id -> sorted [(date, value)]. incoming_keys: (series, date) pairs as received."""
    results = []
    counts = defaultdict(int)
    for k in incoming_keys:
        counts[k] += 1
    dups = defaultdict(list)
    for (s, d), n in counts.items():
        if n > 1:
            dups[s].append(d)

    for s, rows in sorted(history.items()):
        if not rows:
            results.append(Check(s, "freshness", "FAIL", "no data loaded"))
            continue
        lo, hi = RANGES.get(s, (float("-inf"), float("inf")))
        bad = [(d, v) for d, v in rows if not lo <= v <= hi]
        results.append(Check(s, "range", "FAIL" if bad else "PASS",
                             f"{len(bad)} values outside [{lo}, {hi}]" + (f", first {bad[0]}" if bad else "")))

        results.append(Check(s, "duplicates", "FAIL" if dups.get(s) else "PASS",
                             f"duplicate dates in source: {sorted(dups[s])}" if dups.get(s) else "none"))

        age = (as_of - rows[-1][0]).days
        results.append(Check(s, "freshness", "WARN" if age > MAX_STALENESS_DAYS else "PASS",
                             f"latest {rows[-1][0]} ({age} days old)"))

        gaps = [(a, b) for (a, _), (b, _) in zip(rows, rows[1:]) if _weekdays_between(a, b) > MAX_GAP_WEEKDAYS]
        results.append(Check(s, "gaps", "WARN" if gaps else "PASS",
                             f"{len(gaps)} gaps > {MAX_GAP_WEEKDAYS} weekdays" + (f", e.g. {gaps[0][0]}→{gaps[0][1]}" if gaps else "")))

        mode, limit = JUMP_LIMIT[_kind(s)]
        jumps = []
        for (_, v0), (d1, v1) in zip(rows, rows[1:]):
            move = abs(v1 / v0 - 1) if mode == "relative" and v0 else abs(v1 - v0)
            if move > limit:
                jumps.append((d1, round(move, 4)))
        results.append(Check(s, "jumps", "WARN" if jumps else "PASS",
                             f"{len(jumps)} one-day moves above {limit}{' (relative)' if mode == 'relative' else ' pts'}"
                             + (f", e.g. {jumps[0]}" if jumps else "")))
    return results
