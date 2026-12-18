"""Build the website JSON from the database: latest values, history for charts, data quality."""

from datetime import date, timedelta

from . import __version__
from .source import SERIES

ATTRIBUTION = ("Source: Bank of Canada (Valet API), reused under the Bank of Canada terms of use. "
               "Exchange rates are indicative only. Not endorsed by the Bank of Canada.")


def build(conn, result: dict, as_of: date) -> dict:
    cutoff = (as_of - timedelta(days=366)).isoformat()
    series_out = []
    for s, (name, unit) in SERIES.items():
        rows = [(r[0], float(r[1])) for r in conn.execute(
            "SELECT obs_date, value FROM observations WHERE series_id=? AND obs_date>=? ORDER BY obs_date", (s, cutoff))]
        if not rows:
            continue
        latest_d, latest_v = rows[-1]
        year_ago = rows[0][1]
        weekly = rows[::5] + ([rows[-1]] if (len(rows) - 1) % 5 else [])     # ~1 point per week for charts
        series_out.append({
            "id": s, "name": name, "unit": unit, "latest_date": latest_d, "latest": latest_v,
            "change_1y": round(latest_v - year_ago, 4), "observations_1y": len(rows),
            "history": [{"d": d, "v": v} for d, v in weekly],
        })
    run = dict(conn.execute("SELECT * FROM load_runs WHERE run_id=?", (result["run_id"],)).fetchone())
    checks = [dict(r) for r in conn.execute(
        "SELECT series_id, check_name, status, detail FROM dq_results WHERE run_id=? ORDER BY series_id, check_name",
        (result["run_id"],))]
    return {
        "meta": {"data_source": "Bank of Canada Valet API (real public data)", "attribution": ATTRIBUTION,
                 "terms_url": "https://www.bankofcanada.ca/terms/", "engine_version": __version__,
                 "as_of": as_of.isoformat()},
        "run": {k: run[k] for k in ("status", "rows_received", "rows_inserted", "rows_updated", "rows_rejected", "message")},
        "series": series_out,
        "quality": checks,
    }
