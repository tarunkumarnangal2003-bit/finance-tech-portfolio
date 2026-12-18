"""Build the website JSON from company facts. All money values in USD millions."""
from __future__ import annotations

from . import __version__
from .analysis import Scenario, checks, dcf, ratios, sensitivity
from .fundamentals import extract

# Stated assumptions, not forecasts of what will happen. Each scenario changes
# three levers so readers can see which one moves value most.
SCENARIOS = [
    Scenario("Bear", growth_y1=0.10, discount_rate=0.11, terminal_growth=0.025),
    Scenario("Base", growth_y1=0.20, discount_rate=0.10, terminal_growth=0.03),
    Scenario("Bull", growth_y1=0.28, discount_rate=0.09, terminal_growth=0.035),
]
RATES = [0.08, 0.09, 0.10, 0.11, 0.12]
TGS = [0.02, 0.025, 0.03, 0.035, 0.04]
M = 1e6


def _m(x):
    return None if x is None else round(x / M, 1)


def build(facts: dict, cik: int, as_of: str, years: int = 6) -> dict:
    rows = extract(facts, years)
    qc = checks(rows)
    rat = ratios(rows)
    latest = rows[-1].values
    base_fcf = latest["cfo"] - latest.get("capex", 0.0)
    net_cash = latest.get("cash", 0.0) + latest.get("marketable_securities", 0.0) - latest.get("debt", 0.0)
    shares = latest["diluted_shares"]
    scen = [dcf(base_fcf, net_cash, shares, s) for s in SCENARIOS]
    base = SCENARIOS[1]
    filings = sorted({src.split(" | ")[2] + " " + src.split(" | ")[1] for r in rows for src in r.sources.values()})
    return {
        "meta": {
            "data_source": "SEC EDGAR XBRL company facts (public filings). Not simulated.",
            "company": facts["entityName"], "cik": cik, "as_of": as_of, "engine_version": __version__,
            "units": "USD millions unless stated",
            "disclaimer": "Educational model. Not investment advice. Output depends entirely on the stated assumptions; no market price is used or implied.",
            "filings": filings,
        },
        "years": [
            {**{k: (_m(v) if k in ("revenue", "fcf") else (None if v is None else round(v, 4))) for k, v in r.items() if k != "fiscal_year_end"},
             "fiscal_year_end": r["fiscal_year_end"]}
            for r in rat
        ],
        "raw": [{"fiscal_year_end": r.fiscal_year_end, **{k: _m(v) if k != "diluted_shares" else round(v / M, 2) for k, v in r.values.items()},
                 "sources": r.sources} for r in rows],
        "inputs": {"base_fcf": _m(base_fcf), "net_cash": _m(net_cash), "diluted_shares_m": round(shares / M, 2)},
        "scenarios": [{**{k: (round(v, 4) if isinstance(v, float) and k in ("growth_y1", "discount_rate", "terminal_growth", "terminal_share") else v)
                          for k, v in s.items() if k not in ("path",)},
                       "pv_forecast": _m(s["pv_forecast"]), "pv_terminal": _m(s["pv_terminal"]),
                       "enterprise_value": _m(s["enterprise_value"]), "equity_value": _m(s["equity_value"]),
                       "per_share": round(s["per_share"], 2)} for s in scen],
        "base_path": [{"year": p["year"], "growth": round(p["growth"], 4), "fcf": _m(p["fcf"]), "pv": _m(p["pv"])} for p in scen[1]["path"]],
        "sensitivity": {"growth_y1": base.growth_y1, "terminal_growths": TGS,
                        "rows": [{"discount_rate": r["discount_rate"], "values": [round(x, 2) for x in r["values"]]}
                                 for r in sensitivity(base_fcf, net_cash, shares, base.growth_y1, RATES, TGS)]},
        "checks": qc,
    }
