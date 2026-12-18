import io
import json
import urllib.error
from datetime import date

import pytest

from findata import export
from findata.pipeline import connect, run
from findata.source import SERIES, SourceError, fetch, validate_payload
from findata.transform import normalize
from helpers import payload, weekdays

DAYS = weekdays(date(2026, 11, 2), 30)
AS_OF = DAYS[-1]
S = list(SERIES)


def status(result, series, check):
    return next(c.status for c in result["checks"] if c.series_id == series and c.check == check)


# --- transform ---------------------------------------------------------------

def test_normalize_makes_one_numeric_row_per_series_and_date():
    rows, rejected = normalize(payload(DAYS[:3]), S)
    assert len(rows) == 3 * len(S) and rejected == []
    assert isinstance(rows[0].value, float)


def test_bad_values_are_rejected_with_a_reason_not_dropped():
    p = payload(DAYS[:2], {("FXUSDCAD", DAYS[0].isoformat()): {"v": "n/a"}})
    p["observations"].append({"d": "2026-13-45"})
    rows, rejected = normalize(p, S)
    assert sorted(r.reason for r in rejected) == ["invalid date", "non-numeric value"]
    assert len(rows) == 2 * len(S) - 1


def test_missing_cell_is_skipped_and_revision_flag_kept():
    p = payload(DAYS[:1], {("V39079", DAYS[0].isoformat()): None,
                           ("FXEURCAD", DAYS[0].isoformat()): {"v": "1.5", "r": 1}})
    rows, _ = normalize(p, S)
    assert "V39079" not in {r.series_id for r in rows}
    assert next(r for r in rows if r.series_id == "FXEURCAD").revised


# --- load: idempotency --------------------------------------------------------

def test_reloading_the_same_data_changes_nothing():
    conn = connect()
    first = run(conn, "2026-01-01", AS_OF, payload(DAYS))
    second = run(conn, "2026-01-01", AS_OF, payload(DAYS))
    assert first["inserted"] == 30 * len(S)
    assert (second["inserted"], second["updated"]) == (0, 0)
    assert conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == 30 * len(S)


def test_a_revised_value_updates_in_place():
    conn = connect()
    run(conn, "2026-01-01", AS_OF, payload(DAYS))
    revised = run(conn, "2026-01-01", AS_OF, payload(DAYS, {("FXUSDCAD", DAYS[5].isoformat()): {"v": "1.4123", "r": 1}}))
    assert (revised["inserted"], revised["updated"]) == (0, 1)
    v = conn.execute("SELECT value FROM observations WHERE series_id='FXUSDCAD' AND obs_date=?", (DAYS[5].isoformat(),)).fetchone()[0]
    assert float(v) == 1.4123


# --- quality ------------------------------------------------------------------

def test_clean_data_passes_every_check():
    result = run(connect(), "2026-01-01", AS_OF, payload(DAYS))
    assert {c.status for c in result["checks"]} == {"PASS"}


def test_unit_error_fails_range_check():
    r = run(connect(), "2026-01-01", AS_OF, payload(DAYS, {("FXUSDCAD", DAYS[9].isoformat()): {"v": "1400.0"}}))
    assert status(r, "FXUSDCAD", "range") == "FAIL"


def test_gap_jump_and_staleness_are_warned():
    gap = {(s, d.isoformat()): None for s in S for d in DAYS[10:15]}
    jump = {("BD.CDN.10YR.DQ.YLD", DAYS[20].isoformat()): {"v": "4.20"}}
    r = run(connect(), "2026-01-01", date(2027, 1, 15), payload(DAYS, {**gap, **jump}))
    assert status(r, "FXUSDCAD", "gaps") == "WARN"
    assert status(r, "BD.CDN.10YR.DQ.YLD", "jumps") == "WARN"
    assert status(r, "V39079", "freshness") == "WARN"


def test_duplicate_dates_in_source_fail():
    p = payload(DAYS[:3])
    p["observations"].append(dict(p["observations"][0]))
    r = run(connect(), "2026-01-01", DAYS[2], p)
    assert status(r, "FXUSDCAD", "duplicates") == "FAIL"


# --- extract: retries and failures ---------------------------------------------

class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_fetch_retries_then_succeeds():
    calls = []
    good = json.dumps(payload(DAYS[:2])).encode()

    def opener(url, timeout):
        calls.append(url)
        if len(calls) < 3:
            raise urllib.error.URLError("connection reset")
        return FakeResponse(good)

    out = fetch(S, "2026-01-01", opener=opener, sleep=lambda s: None)
    assert len(calls) == 3 and "start_date=2026-01-01" in calls[0]
    assert len(out["observations"]) == 2


def test_fetch_gives_up_with_a_clear_error():
    def opener(url, timeout):
        raise TimeoutError("timed out")
    with pytest.raises(SourceError, match="after 3 attempts"):
        fetch(S, "2026-01-01", opener=opener, sleep=lambda s: None)


def test_changed_api_format_fails_loudly():
    with pytest.raises(SourceError):
        validate_payload({"data": []}, S)
    with pytest.raises(SourceError, match="not returned"):
        validate_payload({"observations": [], "seriesDetail": {}}, S)


def test_failed_run_is_logged_and_loads_nothing():
    conn = connect()

    def broken(series, start):
        raise SourceError("service unavailable")
    with pytest.raises(SourceError):
        run(conn, "2026-01-01", AS_OF, fetcher=broken)
    st, msg = conn.execute("SELECT status, message FROM load_runs").fetchone()
    assert st == "FAILED" and "service unavailable" in msg
    assert conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == 0


# --- export -------------------------------------------------------------------

def test_export_carries_attribution_and_history():
    conn = connect()
    result = run(conn, "2026-01-01", AS_OF, payload(DAYS))
    out = export.build(conn, result, AS_OF)
    assert "Bank of Canada" in out["meta"]["attribution"] and "Not endorsed" in out["meta"]["attribution"]
    assert {s["id"] for s in out["series"]} == set(S)
    assert out["series"][0]["history"][-1]["d"] == AS_OF.isoformat()
    assert out["run"]["status"] == "COMPLETED"
