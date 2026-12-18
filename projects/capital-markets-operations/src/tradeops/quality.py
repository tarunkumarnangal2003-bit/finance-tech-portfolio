"""Data-quality checks on internal trade bookings.

Bad data should be caught BEFORE matching. If a trade with a broken identifier
is sent to matching, it shows up as a confusing "missing" break instead of the
real problem. So failed trades are quarantined and reported separately.
"""

from dataclasses import dataclass

from .isin import is_valid_isin

VALID_CURRENCIES = {"CAD", "USD"}
VALID_SIDES = {"BUY", "SELL"}


@dataclass
class DQIssue:
    trade_id: str
    rule: str
    detail: str


def check_trades(trades: list, instruments: list) -> list:
    """Run every rule on every trade and return all issues found."""
    known = {i.isin: i for i in instruments}
    issues = []
    seen_ids = set()

    for t in trades:
        def flag(rule: str, detail: str) -> None:
            issues.append(DQIssue(t.trade_id, rule, detail))

        if t.trade_id in seen_ids:
            flag("DUPLICATE_TRADE_ID", "Trade id appears more than once")
        seen_ids.add(t.trade_id)

        if not is_valid_isin(t.isin):
            flag("INVALID_ISIN", f"{t.isin} fails format or check-digit validation")
        elif t.isin not in known:
            flag("UNKNOWN_INSTRUMENT", f"{t.isin} is not in the security master")

        if t.settle_date < t.trade_date:
            flag("SETTLE_BEFORE_TRADE", f"settle {t.settle_date} is before trade {t.trade_date}")
        if t.quantity <= 0:
            flag("NON_POSITIVE_QUANTITY", f"quantity {t.quantity}")
        if t.price <= 0:
            flag("NON_POSITIVE_PRICE", f"price {t.price}")
        if t.side not in VALID_SIDES:
            flag("INVALID_SIDE", f"side {t.side!r}")
        if t.currency not in VALID_CURRENCIES:
            flag("UNKNOWN_CURRENCY", f"currency {t.currency!r}")
        elif t.isin in known and known[t.isin].currency != t.currency:
            flag("CURRENCY_MISMATCH", f"booked in {t.currency}, instrument trades in {known[t.isin].currency}")

    return issues


def quarantined_ids(issues: list) -> set:
    """Trade ids that must be held back from matching."""
    return {i.trade_id for i in issues}
