"""Data structures used across the engine.

Dataclasses keep each record's fields explicit and typed, which makes the
matching and validation code easier to read than passing raw dictionaries.
"""

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Instrument:
    """Reference data for a security. All instruments here are SIMULATED."""

    isin: str
    name: str
    asset_class: str          # EQUITY | FIXED_INCOME | DERIVATIVE
    currency: str             # CAD | USD
    multiplier: int = 1       # 100 for a standard listed equity option
    coupon_rate: float = 0.0  # bonds only, e.g. 0.04 for 4%
    maturity: Optional[date] = None
    day_count: str = ""       # ACT/365F | 30/360 (bonds only)


@dataclass
class Trade:
    """A trade as booked in our internal system (the 'books and records')."""

    trade_id: str
    trade_date: date
    settle_date: date
    isin: str
    asset_class: str
    side: str                 # BUY | SELL
    quantity: float           # shares, bond face amount, or option contracts
    price: float              # per share, % of face for bonds, premium per unit for options
    currency: str
    counterparty: str
    account: str              # settlement account / standing settlement instruction
    accrued_interest: float = 0.0
    net_amount: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Confirmation:
    """The counterparty's version of a trade (e.g. a broker confirmation)."""

    confirm_id: str
    our_ref: Optional[str]    # the counterparty quotes our trade_id; can be missing
    trade_date: date
    settle_date: date
    isin: str
    side: str
    quantity: float
    price: float
    currency: str
    counterparty: str
    account: str
    net_amount: float

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class CustodySettlement:
    """The custodian's report of whether a trade actually settled."""

    trade_id: str
    settled: bool
    settled_on: Optional[date] = None
    fail_reason: str = ""


@dataclass
class SimulatedDay:
    """Everything the simulator produces for one business day."""

    as_of: date
    instruments: list = field(default_factory=list)
    trades: list = field(default_factory=list)
    confirmations: list = field(default_factory=list)
    custody: list = field(default_factory=list)
    injected_breaks: dict = field(default_factory=dict)   # trade_id/confirm_id -> break type
    injected_dq: dict = field(default_factory=dict)       # trade_id -> data-quality issue
