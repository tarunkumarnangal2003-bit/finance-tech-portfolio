"""Synthetic company-facts payloads in EDGAR's exact structure."""

def fact(val, end, start=None, form="10-K", filed="2025-02-01", accn="0000000000-25-000001", fp="FY"):
    f = {"val": val, "end": end, "form": form, "filed": filed, "accn": accn, "fp": fp, "fy": int(end[:4])}
    if start:
        f["start"] = start
    return f


def company(years=(2021, 2022, 2023, 2024), rev_tag_switch=2023):
    """Revenue 1000 growing 20%/yr, GP 50%, OI 10%, NI 8%, CFO 15%, capex 2%, SBC 5%."""
    g = {}
    def add(tag, f, unit="USD"):
        g.setdefault(tag, {"units": {}})["units"].setdefault(unit, []).append(f)
    for i, y in enumerate(years):
        rev = 1000e6 * 1.2 ** i
        s, e = f"{y}-01-01", f"{y}-12-31"
        filed = f"{y + 1}-02-10"
        accn = f"0000000000-{str(y + 1)[2:]}-000001"
        tag = "RevenueFromContractWithCustomerExcludingAssessedTax" if y >= rev_tag_switch else "Revenues"
        add(tag, fact(rev, e, s, filed=filed, accn=accn))
        add(tag, fact(rev / 4, f"{y}-03-31", s, form="10-Q", filed=filed, accn=accn))   # quarterly noise
        add(tag, fact(rev / 4, e, f"{y}-10-01", filed=filed, accn=accn))                  # Q4 inside the 10-K
        for t, k in [("GrossProfit", .5), ("OperatingIncomeLoss", .1), ("NetIncomeLoss", .08),
                     ("NetCashProvidedByUsedInOperatingActivities", .15),
                     ("PaymentsToAcquirePropertyPlantAndEquipment", .02), ("ShareBasedCompensation", .05)]:
            add(t, fact(rev * k, e, s, filed=filed, accn=accn))
        add("WeightedAverageNumberOfDilutedSharesOutstanding", fact(100e6, e, s, filed=filed, accn=accn), "shares")
        add("CashAndCashEquivalentsAtCarryingValue", fact(500e6, e, filed=filed, accn=accn))
        add("LongTermDebt", fact(200e6, e, filed=filed, accn=accn))
        add("StockholdersEquity", fact(2000e6, e, filed=filed, accn=accn))
    return {"cik": 1, "entityName": "Example Corp", "facts": {"us-gaap": g, "dei": {}}}
