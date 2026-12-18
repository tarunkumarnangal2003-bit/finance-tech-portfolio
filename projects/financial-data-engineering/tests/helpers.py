"""SYNTHETIC test payloads in the Valet API's format. Values are made up for tests only."""

from datetime import date, timedelta

from findata.source import SERIES


def weekdays(start: date, n: int) -> list:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def payload(days: list, overrides: dict = None) -> dict:
    """Build a Valet-shaped payload. overrides: {(series, iso_date): raw_cell or None to omit}."""
    base = {"FXUSDCAD": 1.40, "FXEURCAD": 1.50, "FXGBPCAD": 1.75, "V39079": 2.75,
            "BD.CDN.2YR.DQ.YLD": 2.60, "BD.CDN.10YR.DQ.YLD": 3.40}
    overrides = overrides or {}
    obs = []
    for i, d in enumerate(days):
        rec = {"d": d.isoformat()}
        for s, v in base.items():
            key = (s, d.isoformat())
            if key in overrides:
                if overrides[key] is not None:
                    rec[s] = overrides[key]
                continue
            rec[s] = {"v": f"{v + 0.001 * (i % 5):.4f}"}
        obs.append(rec)
    return {"terms": {"url": "https://www.bankofcanada.ca/terms/"},
            "seriesDetail": {s: {"label": n} for s, (n, _) in SERIES.items()}, "observations": obs}
