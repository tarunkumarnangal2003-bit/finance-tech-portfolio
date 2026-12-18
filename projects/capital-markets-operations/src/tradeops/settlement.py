"""Settlement status: did each trade actually settle on its contractual date?

Matching tells us whether we and the counterparty AGREE on a trade.
Settlement tells us whether cash and securities actually MOVED.
A trade can be perfectly matched and still fail to settle, for example when
the selling broker does not have the shares to deliver.
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from .matching import business_days_between


@dataclass
class SettlementStatus:
    trade_id: str
    settle_date: date
    status: str            # PENDING | SETTLED | FAILED | NO_CUSTODY_RECORD
    fail_reason: str = ""
    days_overdue: int = 0
    asset_class: str = ""
    net_amount: float = 0.0
    currency: str = ""


def settlement_statuses(trades: list, custody: list, as_of: date, quarantined: set) -> list:
    """Classify each clean trade's settlement status as of the end of `as_of`."""
    custody_by_id = {c.trade_id: c for c in custody}
    out = []
    for t in trades:
        if t.trade_id in quarantined:
            continue
        rec: Optional[object] = custody_by_id.get(t.trade_id)
        base = dict(trade_id=t.trade_id, settle_date=t.settle_date, asset_class=t.asset_class,
                    net_amount=t.net_amount, currency=t.currency)
        if t.settle_date > as_of:
            out.append(SettlementStatus(status="PENDING", **base))
        elif rec is None:
            out.append(SettlementStatus(status="NO_CUSTODY_RECORD",
                                        days_overdue=business_days_between(t.settle_date, as_of), **base))
        elif rec.settled:
            out.append(SettlementStatus(status="SETTLED", **base))
        else:
            out.append(SettlementStatus(status="FAILED", fail_reason=rec.fail_reason,
                                        days_overdue=business_days_between(t.settle_date, as_of), **base))
    return out
