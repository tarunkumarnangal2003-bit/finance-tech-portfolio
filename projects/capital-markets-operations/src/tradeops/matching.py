"""Trade matching: compare our bookings with counterparty confirmations.

Matching runs in two passes:

1. PRIMARY  - the confirmation quotes our trade reference, so we pair on it.
2. SECONDARY - for confirmations with no usable reference, look for exactly one
   unpaired trade with the same counterparty, security, side, quantity and trade
   date, and a price within tolerance. If there is not exactly one candidate,
   we do NOT guess; the confirmation stays unmatched for a person to review.

Once paired, each field is compared. Prices and cash amounts are compared with
a tolerance, because systems round differently; everything else must be exact.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from .conventions import add_business_days

# Tolerances. 1 basis point = 0.01% = 0.0001.
PRICE_TOLERANCE_BPS = 1.0
AMOUNT_TOLERANCE_BPS = 1.0
AMOUNT_TOLERANCE_MIN = 1.00          # never flag differences smaller than 1 currency unit

# Fields compared on matched pairs, in priority order. When several fields
# differ, the first one becomes the break category (the most likely root cause:
# e.g. a wrong quantity also makes the cash amount wrong).
FIELD_PRIORITY = ["side", "quantity", "price", "settle_date", "account", "net_amount"]
CATEGORY_FOR_FIELD = {
    "side": "SIDE_MISMATCH",
    "quantity": "QUANTITY_MISMATCH",
    "price": "PRICE_MISMATCH",
    "settle_date": "SETTLE_DATE_MISMATCH",
    "account": "ACCOUNT_MISMATCH",
    "net_amount": "AMOUNT_MISMATCH",
}

# Illustrative fixed FX rate, used ONLY to rank exceptions by size in one currency.
FX_TO_CAD = {"CAD": 1.0, "USD": 1.37}


@dataclass
class ReconResult:
    status: str                       # MATCHED | BREAK
    category: str                     # MATCHED, or the break category
    trade_id: Optional[str] = None
    confirm_id: Optional[str] = None
    method: str = ""                  # PRIMARY | SECONDARY | ""
    mismatched_fields: list = field(default_factory=list)
    asset_class: str = ""
    counterparty: str = ""
    currency: str = ""
    net_amount: float = 0.0
    amount_difference: float = 0.0
    trade_date: Optional[date] = None
    severity: str = ""


def within_bps(a: float, b: float, bps: float) -> bool:
    """True if a and b differ by at most `bps` basis points of b."""
    if b == 0:
        return a == 0
    return abs(a - b) / abs(b) <= bps / 10_000


def amounts_agree(a: float, b: float) -> bool:
    return abs(a - b) <= max(AMOUNT_TOLERANCE_MIN, abs(b) * AMOUNT_TOLERANCE_BPS / 10_000)


def compare_fields(trade, confirm) -> list:
    """Return the list of fields that disagree, in priority order."""
    diffs = []
    if trade.side != confirm.side:
        diffs.append("side")
    if trade.quantity != confirm.quantity:
        diffs.append("quantity")
    if not within_bps(confirm.price, trade.price, PRICE_TOLERANCE_BPS):
        diffs.append("price")
    if trade.settle_date != confirm.settle_date:
        diffs.append("settle_date")
    if trade.account != confirm.account:
        diffs.append("account")
    if not amounts_agree(confirm.net_amount, trade.net_amount):
        diffs.append("net_amount")
    return diffs


def severity(category: str, net_amount: float, currency: str) -> str:
    """Rank an exception. Side errors are always high: they double the intended exposure."""
    cad = abs(net_amount) * FX_TO_CAD.get(currency, 1.0)
    if category == "SIDE_MISMATCH" or cad >= 1_000_000:
        return "HIGH"
    if cad >= 100_000:
        return "MEDIUM"
    return "LOW"


def _economic_key(c) -> tuple:
    return (c.counterparty, c.our_ref, c.isin, c.side, c.quantity, c.price, c.trade_date, c.settle_date)


def match(trades: list, confirmations: list, quarantined: set,
          asset_class_by_isin: Optional[dict] = None) -> list:
    """Reconcile clean internal trades against confirmations. Returns one result per item."""
    results = []
    trades_by_id = {t.trade_id: t for t in trades if t.trade_id not in quarantined}
    paired_trade_ids = set()
    pending_secondary = []

    # Pass 0: duplicates. Keep the first copy, flag the rest.
    seen = set()
    unique_confirms = []
    for c in confirmations:
        key = _economic_key(c)
        if key in seen:
            results.append(ReconResult("BREAK", "DUPLICATE_CONFIRMATION", trade_id=c.our_ref,
                                       confirm_id=c.confirm_id, counterparty=c.counterparty,
                                       currency=c.currency, net_amount=c.net_amount,
                                       trade_date=c.trade_date))
            continue
        seen.add(key)
        unique_confirms.append(c)

    def record_pair(trade, confirm, method):
        paired_trade_ids.add(trade.trade_id)
        diffs = compare_fields(trade, confirm)
        category = CATEGORY_FOR_FIELD[diffs[0]] if diffs else "MATCHED"
        # A secondary match where the counterparty quoted a DIFFERENT reference is
        # still a match on economics, but the wrong reference is recorded so an
        # analyst can ask the counterparty to correct their records.
        noted = list(diffs)
        if method == "SECONDARY" and confirm.our_ref and confirm.our_ref != trade.trade_id:
            noted.append("reference")
        results.append(ReconResult(
            status="BREAK" if diffs else "MATCHED", category=category,
            trade_id=trade.trade_id, confirm_id=confirm.confirm_id, method=method,
            mismatched_fields=noted, asset_class=trade.asset_class,
            counterparty=trade.counterparty, currency=trade.currency,
            net_amount=trade.net_amount,
            amount_difference=round(confirm.net_amount - trade.net_amount, 2),
            trade_date=trade.trade_date,
        ))

    # Pass 1: primary match on our trade reference.
    for c in unique_confirms:
        if c.our_ref in quarantined:
            results.append(ReconResult("BREAK", "BLOCKED_BY_DATA_QUALITY", trade_id=c.our_ref,
                                       confirm_id=c.confirm_id, counterparty=c.counterparty,
                                       currency=c.currency, net_amount=c.net_amount,
                                       trade_date=c.trade_date))
        elif c.our_ref in trades_by_id and c.our_ref not in paired_trade_ids:
            record_pair(trades_by_id[c.our_ref], c, "PRIMARY")
        else:
            pending_secondary.append(c)

    # Pass 2: secondary match on economic details, only when exactly one candidate exists.
    for c in pending_secondary:
        candidates = [
            t for t in trades_by_id.values()
            if t.trade_id not in paired_trade_ids
            and (t.counterparty, t.isin, t.side, t.quantity, t.trade_date)
            == (c.counterparty, c.isin, c.side, c.quantity, c.trade_date)
            and within_bps(c.price, t.price, PRICE_TOLERANCE_BPS)
        ]
        if len(candidates) == 1:
            record_pair(candidates[0], c, "SECONDARY")
        else:
            results.append(ReconResult("BREAK", "MISSING_INTERNAL", confirm_id=c.confirm_id,
                                       counterparty=c.counterparty, currency=c.currency,
                                       net_amount=c.net_amount, trade_date=c.trade_date))

    # Pass 3: our trades nobody confirmed.
    for t in trades_by_id.values():
        if t.trade_id not in paired_trade_ids:
            results.append(ReconResult("BREAK", "MISSING_AT_COUNTERPARTY", trade_id=t.trade_id,
                                       asset_class=t.asset_class, counterparty=t.counterparty,
                                       currency=t.currency, net_amount=t.net_amount,
                                       trade_date=t.trade_date))

    confirm_isin = {c.confirm_id: c.isin for c in confirmations}
    for r in results:
        if not r.asset_class and asset_class_by_isin and r.confirm_id in confirm_isin:
            r.asset_class = asset_class_by_isin.get(confirm_isin[r.confirm_id], "UNKNOWN")
        if r.status == "BREAK":
            r.severity = severity(r.category, r.net_amount, r.currency)
    return results


def business_days_between(start: date, end: date) -> int:
    """Age of an item in business days (0 if it is from today)."""
    count, d = 0, start
    while d < end:
        d = add_business_days(d, 1)
        count += 1
    return count
