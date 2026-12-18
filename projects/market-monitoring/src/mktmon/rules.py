"""Validation rules: turn raw bars into alerts.

Each rule records WHEN it could first have fired (`detected_at`). That is what
lets us measure time-to-detect honestly: a gap cannot be detected the minute it
starts, only once enough bars are missing to be sure it is not normal noise.
"""

import math
from collections import defaultdict
from dataclasses import dataclass

GAP_MIN_BARS = 2          # missing bars in a row before alerting
STALE_MIN_BARS = 10       # unchanged prices in a row before alerting
SPIKE_THRESHOLD = 0.03    # |log return| of 3% in one minute, about 37 standard deviations here
LATE_THRESHOLD = 2        # minutes between bar time and arrival


@dataclass
class Alert:
    rule: str             # GAP | STALE | SPIKE | DUPLICATE | LATE | API_ERROR
    symbol: str
    start: int
    end: int
    detected_at: int


def _runs(minutes: list) -> list:
    """Group sorted minutes into consecutive runs: [1,2,3,7,8] -> [(1,3),(7,8)]."""
    runs = []
    for m in minutes:
        if runs and m == runs[-1][1] + 1:
            runs[-1][1] = m
        else:
            runs.append([m, m])
    return [tuple(r) for r in runs]


def check(bars: list, api_errors: list, symbols: list, session_minutes: int) -> list:
    alerts = []
    by_symbol = defaultdict(list)
    for b in bars:
        by_symbol[b.symbol].append(b)

    for s in symbols:
        rows = sorted(by_symbol.get(s, []), key=lambda b: (b.minute, b.received))

        # DUPLICATE: the same minute delivered more than once.
        seen = set()
        for b in rows:
            if b.minute in seen:
                alerts.append(Alert("DUPLICATE", s, b.minute, b.minute, b.received))
            seen.add(b.minute)
        unique = []
        for b in rows:
            if not unique or unique[-1].minute != b.minute:
                unique.append(b)

        # GAP: expected minutes with no bar.
        present = {b.minute for b in unique}
        missing = [m for m in range(session_minutes) if m not in present]
        for a, z in _runs(missing):
            if z - a + 1 >= GAP_MIN_BARS:
                alerts.append(Alert("GAP", s, a, z, a + GAP_MIN_BARS - 1))

        # STALE: identical consecutive prices.
        run_start = 0
        for i in range(1, len(unique) + 1):
            if i < len(unique) and unique[i].price == unique[i - 1].price:
                continue
            length = i - run_start
            if length >= STALE_MIN_BARS:
                a, z = unique[run_start].minute, unique[i - 1].minute
                alerts.append(Alert("STALE", s, a, z, unique[run_start + STALE_MIN_BARS - 1].minute))
            run_start = i

        # SPIKE: a big move out and a big move straight back (a bad tick, not a real move).
        for i in range(1, len(unique) - 1):
            r_in = math.log(unique[i].price / unique[i - 1].price)
            r_out = math.log(unique[i + 1].price / unique[i].price)
            if abs(r_in) > SPIKE_THRESHOLD and abs(r_out) > SPIKE_THRESHOLD and r_in * r_out < 0:
                alerts.append(Alert("SPIKE", s, unique[i].minute, unique[i].minute, unique[i + 1].received))

        # LATE: bars that arrived too long after their timestamp, grouped into runs.
        late = [b.minute for b in unique if b.received - b.minute > LATE_THRESHOLD]
        for a, z in _runs(late):
            first = next(b for b in unique if b.minute == a)
            alerts.append(Alert("LATE", s, a, z, first.received))

    for a, z in _runs(sorted(api_errors)):
        alerts.append(Alert("API_ERROR", "*", a, z, a))
    return alerts
