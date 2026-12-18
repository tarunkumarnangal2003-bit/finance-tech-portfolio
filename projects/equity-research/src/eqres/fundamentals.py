"""Turn raw XBRL facts into one clean row per fiscal year.

Why this is harder than it looks
--------------------------------
* The same number appears many times: every later filing repeats prior years
  as comparatives. We keep, for each period end date, the value from the most
  recently *filed* document, so restatements win.
* Annual filings also contain quarterly figures. A flow item (revenue, cash flow)
  counts as annual only if its period is about one year long (350–380 days).
* Companies switch tags. Revenue may be ``Revenues`` one year and
  ``RevenueFromContractWithCustomerExcludingAssessedTax`` the next, so each
  line item has an ordered list of candidate tags. For each year we take the first
  candidate tag that has a value for that year.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

ANNUAL_FORMS = {"10-K", "10-K/A", "40-F", "40-F/A", "20-F", "20-F/A"}

# line item -> (candidate tags in priority order, kind) ; kind "flow" = over a period, "stock" = at a date
CONCEPTS: dict[str, tuple[list[str], str]] = {
    "revenue": (["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"], "flow"),
    "gross_profit": (["GrossProfit"], "flow"),
    "operating_income": (["OperatingIncomeLoss"], "flow"),
    "net_income": (["NetIncomeLoss", "ProfitLoss"], "flow"),
    "cfo": (["NetCashProvidedByUsedInOperatingActivities"], "flow"),
    "capex": (["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"], "flow"),
    "sbc": (["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"], "flow"),
    "diluted_shares": (["WeightedAverageNumberOfDilutedSharesOutstanding"], "flow"),
    "cash": (["CashAndCashEquivalentsAtCarryingValue"], "stock"),
    "marketable_securities": (["MarketableSecuritiesCurrent", "ShortTermInvestments", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"], "stock"),
    "debt": (["ConvertibleNotesPayable", "LongTermDebt", "ConvertibleDebtNoncurrent", "LongTermDebtNoncurrent"], "stock"),
    "equity": (["StockholdersEquity"], "stock"),
}


@dataclass
class YearRow:
    fiscal_year_end: str
    values: dict[str, float] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)   # item -> "tag | form | accession"


def _days(start: str, end: str) -> int:
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def _annual_points(units: dict, kind: str) -> dict[str, dict]:
    """end date -> latest-filed annual fact for one tag."""
    best: dict[str, dict] = {}
    for unit, facts in units.items():
        if unit not in ("USD", "shares"):
            continue
        for f in facts:
            if f.get("form") not in ANNUAL_FORMS:
                continue
            if kind == "flow":
                if "start" not in f or not 350 <= _days(f["start"], f["end"]) <= 380:
                    continue
            cur = best.get(f["end"])
            if cur is None or f.get("filed", "") > cur.get("filed", ""):
                best[f["end"]] = f
    return best


def fiscal_year_ends(facts: dict) -> list[str]:
    """Fiscal year-end dates, taken from annual revenue periods."""
    gaap = facts["facts"]["us-gaap"]
    ends: set[str] = set()
    for tag in CONCEPTS["revenue"][0]:
        if tag in gaap:
            ends |= set(_annual_points(gaap[tag]["units"], "flow"))
    return sorted(ends)


def extract(facts: dict, years: int = 6) -> list[YearRow]:
    """Annual fundamentals for the most recent ``years`` fiscal years, oldest first."""
    gaap = facts["facts"]["us-gaap"]
    ends = fiscal_year_ends(facts)[-years:]
    rows = {e: YearRow(e) for e in ends}
    for item, (tags, kind) in CONCEPTS.items():
        for tag in tags:
            if tag not in gaap:
                continue
            pts = _annual_points(gaap[tag]["units"], kind)
            for e in ends:
                if item not in rows[e].values and e in pts:
                    f = pts[e]
                    rows[e].values[item] = float(f["val"])
                    rows[e].sources[item] = f"{tag} | {f.get('form')} | {f.get('accn')}"
    return [rows[e] for e in ends]
