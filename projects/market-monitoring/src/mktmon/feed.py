"""Simulated one-minute market-data feed with injected faults.

ALL DATA IS SIMULATED. Symbols carry a SIM prefix. Prices follow a random walk
(geometric Brownian motion) with tiny per-minute volatility, which is a common
textbook model, not a forecast of anything.

The simulator records every fault it injects. That record is the answer key the
monitoring engine is graded against, the same validation idea as Project 1.

Fault types (what a market-data support team sees in real life):
    GAP        bars missing for a few minutes on one symbol (dropped messages)
    STALE      price stops changing although the market is open (frozen feed)
    SPIKE      one bad tick far away from the market, then back (bad print)
    DUPLICATE  the same bar delivered twice (vendor resend)
    LATE       bars arrive minutes after their timestamp (latency)
    OUTAGE     the vendor API fails for every symbol at once (source outage)
"""

import math
import random
from dataclasses import dataclass, field

SYMBOLS = ["SIM.NRC", "SIM.PEL", "SIM.HBK", "SIM.ASW", "SIM.PRC", "SIM.GOC30", "SIM.ONT34", "SIM.USI31"]
SESSION_MINUTES = 390            # 9:30 to 16:00
VOL_PER_MINUTE = 0.0008          # 0.08% per minute, about 1.6% per day


@dataclass
class Bar:
    symbol: str
    minute: int                  # minutes since the open (0..389)
    price: float
    received: int                # minute the bar reached us


@dataclass
class Fault:
    kind: str
    symbol: str                  # "*" for an outage affecting every symbol
    start: int
    end: int                     # inclusive


@dataclass
class Session:
    bars: list = field(default_factory=list)
    api_errors: list = field(default_factory=list)   # minutes when the vendor API returned errors
    faults: list = field(default_factory=list)       # the answer key


def _clean_paths(rng: random.Random) -> dict:
    paths = {}
    for s in SYMBOLS:
        p = rng.uniform(20, 250)
        series = []
        for _ in range(SESSION_MINUTES):
            p *= math.exp(rng.gauss(0, VOL_PER_MINUTE))
            series.append(round(p, 4))
        paths[s] = series
    return paths


def simulate_session(seed: int = 42) -> Session:
    """Generate one trading session of bars with a known set of faults. Same seed, same data."""
    rng = random.Random(seed)
    paths = _clean_paths(rng)
    sess = Session()

    # Faults are placed in separate 30-minute slots so they never overlap on a symbol;
    # overlapping faults are realistic but would make the answer key ambiguous.
    slots = list(range(20, SESSION_MINUTES - 30, 30))
    rng.shuffle(slots)
    outage_start = slots.pop()
    outage = Fault("OUTAGE", "*", outage_start, outage_start + rng.randint(4, 8))
    sess.faults.append(outage)
    sess.api_errors = list(range(outage.start, outage.end + 1))

    plan = []
    for kind in ["GAP", "GAP", "STALE", "STALE", "SPIKE", "SPIKE", "DUPLICATE", "LATE", "LATE"]:
        start = slots.pop()
        symbol = rng.choice(SYMBOLS)
        length = {"GAP": rng.randint(3, 6), "STALE": rng.randint(12, 20), "SPIKE": 0,
                  "DUPLICATE": 0, "LATE": rng.randint(3, 6)}[kind]
        plan.append(Fault(kind, symbol, start, start + length))
    sess.faults += plan
    by_symbol = {}
    for f in plan:
        by_symbol.setdefault(f.symbol, []).append(f)

    for s in SYMBOLS:
        series = paths[s]
        for m, price in enumerate(series):
            if outage.start <= m <= outage.end:
                continue                                   # nothing arrives during an outage
            received = m
            fault = next((f for f in by_symbol.get(s, []) if f.start <= m <= f.end), None)
            if fault and fault.kind == "GAP":
                continue
            if fault and fault.kind == "STALE":
                price = series[fault.start]                # frozen at the first stale price
            if fault and fault.kind == "SPIKE":
                price = round(price * (1 + rng.choice([-1, 1]) * rng.uniform(0.05, 0.12)), 4)
            if fault and fault.kind == "LATE":
                received = m + rng.randint(3, 8)
            sess.bars.append(Bar(s, m, price, received))
            if fault and fault.kind == "DUPLICATE":
                sess.bars.append(Bar(s, m, price, received))
    return sess
