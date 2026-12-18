"""Ratios, a three-stage DCF and sensitivity tables.

Free cash flow (FCF) = cash from operations − capital expenditure.
We deliberately do NOT add back stock-based compensation (SBC): it is a real
cost to shareholders (dilution), so treating it as "free" would flatter the value.

DCF mechanics
-------------
Year-1 FCF = base FCF × (1 + g1). Growth fades in a straight line from g1 to
terminal growth gT over the forecast horizon. Terminal value (Gordon growth) =
FCF_N × (1 + gT) / (r − gT). Enterprise value = Σ PV(FCF_t) + PV(TV).
Equity value = EV + cash and marketable securities − debt.
Per share = equity value ÷ diluted shares.
"""
from __future__ import annotations

from dataclasses import dataclass

from .fundamentals import YearRow


def ratios(rows: list[YearRow]) -> list[dict]:
    out = []
    prev = None
    for r in rows:
        v = r.values
        rev = v.get("revenue")
        fcf = v["cfo"] - v.get("capex", 0.0) if "cfo" in v else None
        d = {
            "fiscal_year_end": r.fiscal_year_end,
            "revenue": rev,
            "revenue_growth": (rev / prev - 1) if rev and prev else None,
            "gross_margin": v["gross_profit"] / rev if rev and "gross_profit" in v else None,
            "operating_margin": v["operating_income"] / rev if rev and "operating_income" in v else None,
            "net_margin": v["net_income"] / rev if rev and "net_income" in v else None,
            "fcf": fcf,
            "fcf_margin": fcf / rev if rev and fcf is not None else None,
            "sbc_pct_revenue": v["sbc"] / rev if rev and "sbc" in v else None,
            "roe": v["net_income"] / v["equity"] if "net_income" in v and v.get("equity") else None,
        }
        out.append(d)
        prev = rev
    return out


@dataclass(frozen=True)
class Scenario:
    name: str
    growth_y1: float        # FCF growth in forecast year 1
    discount_rate: float    # cost of equity / WACC proxy
    terminal_growth: float
    years: int = 10


def dcf(base_fcf: float, net_cash: float, shares: float, s: Scenario) -> dict:
    if s.discount_rate <= s.terminal_growth:
        raise ValueError("discount rate must exceed terminal growth")
    if shares <= 0:
        raise ValueError("shares must be positive")
    fcf, pv_sum, path = base_fcf, 0.0, []
    for t in range(1, s.years + 1):
        g = s.growth_y1 + (s.terminal_growth - s.growth_y1) * (t - 1) / (s.years - 1)
        fcf *= 1 + g
        pv = fcf / (1 + s.discount_rate) ** t
        pv_sum += pv
        path.append({"year": t, "growth": g, "fcf": fcf, "pv": pv})
    tv = fcf * (1 + s.terminal_growth) / (s.discount_rate - s.terminal_growth)
    pv_tv = tv / (1 + s.discount_rate) ** s.years
    ev = pv_sum + pv_tv
    equity = ev + net_cash
    return {
        "scenario": s.name, "growth_y1": s.growth_y1, "discount_rate": s.discount_rate,
        "terminal_growth": s.terminal_growth, "years": s.years,
        "pv_forecast": pv_sum, "pv_terminal": pv_tv, "terminal_share": pv_tv / ev,
        "enterprise_value": ev, "equity_value": equity, "per_share": equity / shares, "path": path,
    }


def sensitivity(base_fcf: float, net_cash: float, shares: float, growth_y1: float,
                rates: list[float], tgs: list[float], years: int = 10) -> list[dict]:
    grid = []
    for r in rates:
        row = {"discount_rate": r, "values": []}
        for g in tgs:
            row["values"].append(dcf(base_fcf, net_cash, shares, Scenario("s", growth_y1, r, g, years))["per_share"])
        grid.append(row)
    return grid


def checks(rows: list[YearRow]) -> list[dict]:
    """Accounting sanity checks on the extracted data (FAIL stops publication)."""
    res = []
    def add(name, status, detail):
        res.append({"check": name, "status": status, "detail": detail})
    latest = rows[-1].values if rows else {}
    need = ["revenue", "cfo", "diluted_shares"]
    miss = [k for k in need if k not in latest]
    add("required items", "FAIL" if miss else "PASS", f"missing {miss}" if miss else "revenue, operating cash flow and diluted shares present")
    bad = [r.fiscal_year_end for r in rows if "gross_profit" in r.values and "revenue" in r.values and r.values["gross_profit"] > r.values["revenue"]]
    add("gross profit ≤ revenue", "FAIL" if bad else "PASS", f"violated in {bad}" if bad else "holds in every year")
    neg = [r.fiscal_year_end for r in rows if r.values.get("revenue", 1) <= 0]
    add("revenue positive", "FAIL" if neg else "PASS", f"non-positive in {neg}" if neg else "positive in every year")
    gaps = [k for k in ("gross_profit", "operating_income", "net_income", "capex", "cash") if any(k not in r.values for r in rows)]
    add("coverage", "WARN" if gaps else "PASS", f"some years missing {gaps}" if gaps else "all items found in every year")
    return res
