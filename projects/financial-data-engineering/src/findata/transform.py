"""Transform: reshape the Valet response into one tidy row per (series, date).

Valet returns one record per DATE with each series nested inside it:
    {"d": "2026-12-16", "FXUSDCAD": {"v": "1.4470"}, "V39079": {"v": "2.75"}}
Databases and analysis work best with a "long" table instead:
    series_id | obs_date   | value
    FXUSDCAD  | 2026-12-16 | 1.4470
Values arrive as TEXT, so they are converted to numbers here. Anything that cannot be
converted is kept as a rejected row with a reason rather than silently dropped.
"""

from dataclasses import dataclass
from datetime import date


@dataclass
class Observation:
    series_id: str
    obs_date: str
    value: float
    revised: bool          # Valet marks some values with "r": 1


@dataclass
class Rejected:
    series_id: str
    obs_date: str
    raw_value: str
    reason: str


def normalize(payload: dict, series: list) -> tuple:
    rows, rejected = [], []
    for record in payload.get("observations", []):
        d = record.get("d", "")
        try:
            date.fromisoformat(d)
        except ValueError:
            rejected.append(Rejected("*", str(d), "", "invalid date"))
            continue
        for s in series:
            cell = record.get(s)
            if cell is None:
                continue                              # series not published that day (normal)
            raw = cell.get("v") if isinstance(cell, dict) else None
            try:
                value = float(raw)
            except (TypeError, ValueError):
                rejected.append(Rejected(s, d, str(raw), "non-numeric value"))
                continue
            rows.append(Observation(s, d, value, bool(cell.get("r"))))
    return rows, rejected
