import io
import json
from urllib.error import URLError

import pytest

from eqres import source
from eqres.analysis import Scenario, checks, dcf, ratios, sensitivity
from eqres.export import build
from eqres.fundamentals import extract
from helpers import company, fact


def test_extract_annual_only_and_tag_switch():
    rows = extract(company())
    assert [r.fiscal_year_end for r in rows] == ["2021-12-31", "2022-12-31", "2023-12-31", "2024-12-31"]
    assert rows[0].values["revenue"] == pytest.approx(1000e6)      # not the Q4 or 10-Q figure
    assert rows[3].values["revenue"] == pytest.approx(1000e6 * 1.2 ** 3)
    assert rows[3].sources["revenue"].startswith("RevenueFromContract")
    assert rows[0].sources["revenue"].startswith("Revenues")


def test_restatement_latest_filing_wins():
    c = company()
    c["facts"]["us-gaap"]["NetIncomeLoss"]["units"]["USD"].append(
        fact(1.0, "2022-12-31", "2022-01-01", filed="2024-02-10", accn="restated"))
    rows = extract(c)
    assert rows[1].values["net_income"] == 1.0
    assert "restated" in rows[1].sources["net_income"]


def test_years_limit():
    assert len(extract(company(), years=2)) == 2


def test_ratios():
    r = ratios(extract(company()))
    assert r[0]["revenue_growth"] is None
    assert r[1]["revenue_growth"] == pytest.approx(0.2)
    assert r[2]["gross_margin"] == pytest.approx(0.5)
    assert r[2]["fcf_margin"] == pytest.approx(0.13)
    assert r[2]["sbc_pct_revenue"] == pytest.approx(0.05)


def test_dcf_matches_hand_calculation_flat_growth():
    # constant 0% growth, r=10%, gT=0: value = perpetuity FCF/r exactly
    out = dcf(100.0, 0.0, 10.0, Scenario("x", 0.0, 0.10, 0.0, years=5))
    assert out["enterprise_value"] == pytest.approx(1000.0)
    assert out["per_share"] == pytest.approx(100.0)


def test_dcf_growth_fades_to_terminal():
    out = dcf(100.0, 50.0, 1.0, Scenario("x", 0.2, 0.1, 0.03, years=10))
    assert out["path"][0]["growth"] == pytest.approx(0.2)
    assert out["path"][-1]["growth"] == pytest.approx(0.03)
    assert out["equity_value"] == pytest.approx(out["enterprise_value"] + 50.0)


def test_dcf_rejects_bad_inputs():
    with pytest.raises(ValueError):
        dcf(1, 0, 1, Scenario("x", 0.1, 0.03, 0.03))
    with pytest.raises(ValueError):
        dcf(1, 0, 0, Scenario("x", 0.1, 0.1, 0.03))


def test_sensitivity_monotonic():
    grid = sensitivity(100, 0, 1, 0.1, [0.08, 0.10, 0.12], [0.02, 0.03])
    col0 = [row["values"][0] for row in grid]
    assert col0 == sorted(col0, reverse=True)                 # higher discount rate -> lower value
    assert all(row["values"][0] < row["values"][1] for row in grid)  # higher terminal growth -> higher value


def test_checks_pass_and_fail():
    rows = extract(company())
    assert all(c["status"] == "PASS" for c in checks(rows))
    rows[-1].values["gross_profit"] = rows[-1].values["revenue"] * 2
    assert any(c["status"] == "FAIL" for c in checks(rows))


def test_build_export_shape():
    out = build(company(), 1, "2026-12-18")
    assert out["meta"]["company"] == "Example Corp"
    assert "Not simulated" in out["meta"]["data_source"]
    assert [s["scenario"] for s in out["scenarios"]] == ["Bear", "Base", "Bull"]
    bear, base, bull = (s["per_share"] for s in out["scenarios"])
    assert bear < base < bull
    assert out["inputs"]["net_cash"] == pytest.approx(300.0)
    assert len(out["sensitivity"]["rows"]) == 5
    json.dumps(out)


def test_fetch_retries_then_succeeds():
    calls, slept = [], []
    body = json.dumps(company()).encode()

    def opener(req, timeout):
        calls.append(req.get_header("User-agent"))
        if len(calls) < 2:
            raise URLError("down")
        return io.BytesIO(body)

    out = source.fetch(1, opener=opener, sleep=slept.append)
    assert out["entityName"] == "Example Corp"
    assert "noreply" in calls[0]
    assert slept == [2]


def test_fetch_rejects_wrong_structure():
    with pytest.raises(source.SourceError):
        source.fetch(1, retries=2, opener=lambda r, timeout: io.BytesIO(b'{"x":1}'), sleep=lambda s: None)


def test_fetch_handles_gzip():
    import gzip
    body = gzip.compress(json.dumps(company()).encode())
    assert source.fetch(1, opener=lambda r, timeout: io.BytesIO(body))["entityName"] == "Example Corp"
