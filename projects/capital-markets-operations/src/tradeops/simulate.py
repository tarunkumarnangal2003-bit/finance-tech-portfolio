"""Simulated market data generator.

ALL DATA PRODUCED HERE IS SIMULATED. Instrument names and identifiers are made
up (the ISINs use the prefix "SIM" so they can never be confused with a real
security), and prices are random numbers within plausible ranges.

The simulator does three things:
1. Books internal trades across equities, fixed income and listed options.
2. Produces the counterparty's confirmations, deliberately injecting known
   breaks (wrong quantity, wrong price, missing confirmation, ...).
3. Produces the custodian's settlement report, including some settlement fails.

Because we know exactly which breaks were injected, the tests can check that the
matching engine finds every one of them and nothing else. This is how you
validate a reconciliation engine: compare its output to a known answer.
"""

import random
from datetime import date, timedelta

from .conventions import accrued_interest, settlement_date
from .isin import make_isin
from .models import Confirmation, CustodySettlement, Instrument, SimulatedDay, Trade

COUNTERPARTIES = ["BROKER-A", "BROKER-B", "BROKER-C", "DEALER-D"]
ACCOUNTS = ["CUST-ACCT-001", "CUST-ACCT-002", "CUST-ACCT-003"]

# Break types the simulator can inject into confirmations, with the share of
# trades affected. The remaining trades get a clean, matching confirmation.
BREAK_RATES = {
    "MISSING_AT_COUNTERPARTY": 0.04,
    "QUANTITY_MISMATCH": 0.03,
    "PRICE_MISMATCH": 0.03,
    "SETTLE_DATE_MISMATCH": 0.02,
    "ACCOUNT_MISMATCH": 0.02,
    "SIDE_MISMATCH": 0.01,
    "AMOUNT_MISMATCH": 0.02,     # same price and quantity, different cash amount
    "DUPLICATE_CONFIRMATION": 0.01,
    # Not breaks - these should still MATCH and prove the engine is not too strict:
    "MISSING_REFERENCE": 0.03,   # no trade reference, matched on economic details
    "PRICE_WITHIN_TOLERANCE": 0.03,
}

DQ_RATES = {
    "INVALID_ISIN": 0.01,
    "SETTLE_BEFORE_TRADE": 0.01,
    "NON_POSITIVE_QUANTITY": 0.01,
    "UNKNOWN_CURRENCY": 0.01,
}

SETTLEMENT_FAIL_RATE = 0.04
FAIL_REASONS = [
    "Counterparty failed to deliver securities",
    "Insufficient cash in settlement account",
    "Standing settlement instruction mismatch at custodian",
]


def build_instruments() -> list:
    """A small, clearly simulated security master."""
    eq = [("SIM Northern Rail Corp", "CAD"), ("SIM Prairie Energy Ltd", "CAD"),
          ("SIM Harbour Bank", "CAD"), ("SIM Atlantic Software Inc", "USD"),
          ("SIM Pacific Retail Co", "USD")]
    instruments = [
        Instrument(make_isin("CA", f"SIMEQ{i:04d}"), name, "EQUITY", ccy)
        for i, (name, ccy) in enumerate(eq, start=1)
    ]
    bonds = [
        ("SIM Govt of Canada 3.25% 2030", "CAD", 0.0325, date(2030, 6, 1), "ACT/365F"),
        ("SIM Province of Ontario 4.10% 2034", "CAD", 0.041, date(2034, 6, 2), "ACT/365F"),
        ("SIM US Industrial Corp 5.00% 2031", "USD", 0.05, date(2031, 3, 15), "30/360"),
    ]
    instruments += [
        Instrument(make_isin("CA", f"SIMFI{i:04d}"), name, "FIXED_INCOME", ccy,
                   coupon_rate=cpn, maturity=mat, day_count=dc)
        for i, (name, ccy, cpn, mat, dc) in enumerate(bonds, start=1)
    ]
    opts = [("SIM Harbour Bank Mar27 C 60", "CAD"), ("SIM Atlantic Software Jun27 P 150", "USD")]
    instruments += [
        Instrument(make_isin("CA", f"SIMOP{i:04d}"), name, "DERIVATIVE", ccy, multiplier=100)
        for i, (name, ccy) in enumerate(opts, start=1)
    ]
    return instruments


def net_amount(instrument: Instrument, quantity: float, price: float, accrued: float) -> float:
    """Cash amount that changes hands at settlement (fees ignored for simplicity).

    Equity:  quantity * price
    Bond:    face * price / 100 + accrued interest   (bond prices are quoted per 100 of face)
    Option:  contracts * premium * multiplier
    """
    if instrument.asset_class == "FIXED_INCOME":
        return round(quantity * price / 100 + accrued, 2)
    return round(quantity * price * instrument.multiplier, 2)


def _random_trade_economics(rng: random.Random, inst: Instrument):
    if inst.asset_class == "EQUITY":
        return rng.choice([100, 200, 500, 1000, 2500, 5000]), round(rng.uniform(20, 250), 2)
    if inst.asset_class == "FIXED_INCOME":
        return rng.choice([100_000, 250_000, 500_000, 1_000_000, 5_000_000]), round(rng.uniform(95, 105), 3)
    return rng.choice([5, 10, 25, 50, 100]), round(rng.uniform(0.5, 15), 2)


def _previous_business_days(as_of: date, count: int) -> list:
    days, d = [], as_of
    while len(days) < count:
        if d.weekday() < 5:
            days.append(d)
        d -= timedelta(days=1)
    return sorted(days)


def simulate_day(as_of: date = date(2026, 12, 15), n_trades: int = 400, seed: int = 42) -> SimulatedDay:
    """Generate one reconciliation day of simulated data. Same seed -> same data."""
    rng = random.Random(seed)
    instruments = build_instruments()
    by_isin = {i.isin: i for i in instruments}
    trade_dates = _previous_business_days(as_of, 4)  # today and the three prior business days
    day = SimulatedDay(as_of=as_of, instruments=instruments)

    # 1) Internal bookings ------------------------------------------------------
    for n in range(1, n_trades + 1):
        inst = rng.choice(instruments)
        td = rng.choice(trade_dates)
        sd = settlement_date(td, inst.asset_class)
        qty, px = _random_trade_economics(rng, inst)
        ai = 0.0
        if inst.asset_class == "FIXED_INCOME":
            ai = accrued_interest(qty, inst.coupon_rate, inst.maturity, sd, 2, inst.day_count)
        day.trades.append(Trade(
            trade_id=f"T{n:06d}", trade_date=td, settle_date=sd, isin=inst.isin,
            asset_class=inst.asset_class, side=rng.choice(["BUY", "SELL"]), quantity=qty,
            price=px, currency=inst.currency, counterparty=rng.choice(COUNTERPARTIES),
            account=rng.choice(ACCOUNTS), accrued_interest=ai,
            net_amount=net_amount(inst, qty, px, ai),
        ))

    # 2) Data-quality problems in our own bookings (these trades get clean confirms;
    #    the engine should quarantine the trade and block the confirm).
    dq_candidates = rng.sample(day.trades, k=sum(round(r * n_trades) for r in DQ_RATES.values()))
    cursor = 0
    for issue, rate in DQ_RATES.items():
        for trade in dq_candidates[cursor: cursor + round(rate * n_trades)]:
            day.injected_dq[trade.trade_id] = issue
        cursor += round(rate * n_trades)

    # 3) Counterparty confirmations with injected breaks ------------------------
    clean = [t for t in day.trades if t.trade_id not in day.injected_dq]
    rng.shuffle(clean)
    assignments, cursor = {}, 0
    for brk, rate in BREAK_RATES.items():
        for trade in clean[cursor: cursor + round(rate * n_trades)]:
            assignments[trade.trade_id] = brk
        cursor += round(rate * n_trades)

    # Build confirmations from the CLEAN version of each trade (before DQ damage).
    for confirm_no, trade in enumerate(day.trades, start=1):
        brk = assignments.get(trade.trade_id)
        if brk == "MISSING_AT_COUNTERPARTY":
            day.injected_breaks[trade.trade_id] = brk
            continue
        inst = by_isin[trade.isin]
        c = Confirmation(
            confirm_id=f"C{confirm_no:06d}", our_ref=trade.trade_id, trade_date=trade.trade_date,
            settle_date=trade.settle_date, isin=trade.isin, side=trade.side, quantity=trade.quantity,
            price=trade.price, currency=trade.currency, counterparty=trade.counterparty,
            account=trade.account, net_amount=trade.net_amount,
        )
        if brk == "QUANTITY_MISMATCH":
            c.quantity = trade.quantity * 2
        elif brk == "PRICE_MISMATCH":
            c.price = round(trade.price * 1.01, 4)           # 1% off: well beyond tolerance
        elif brk == "PRICE_WITHIN_TOLERANCE":
            c.price = round(trade.price * 1.00002, 6)        # 0.2 bp: rounding noise, should match
        elif brk == "SETTLE_DATE_MISMATCH":
            c.settle_date = trade.settle_date + timedelta(days=1)
        elif brk == "ACCOUNT_MISMATCH":
            c.account = "CUST-ACCT-999"
        elif brk == "SIDE_MISMATCH":
            c.side = "SELL" if trade.side == "BUY" else "BUY"
        elif brk == "MISSING_REFERENCE":
            c.our_ref = None
        if brk in ("QUANTITY_MISMATCH", "PRICE_MISMATCH", "PRICE_WITHIN_TOLERANCE"):
            c.net_amount = net_amount(inst, c.quantity, c.price, trade.accrued_interest)
        if brk == "AMOUNT_MISMATCH":
            # 10-100 basis points off: e.g. the counterparty used different accrued interest
            c.net_amount = round(trade.net_amount * (1 + rng.choice([-1, 1]) * rng.uniform(0.001, 0.01)), 2)
        day.confirmations.append(c)
        if brk == "DUPLICATE_CONFIRMATION":
            dup = Confirmation(**{**c.to_dict(), "confirm_id": f"C{confirm_no:06d}D"})
            day.confirmations.append(dup)
            day.injected_breaks[dup.confirm_id] = brk
        elif brk:
            day.injected_breaks[trade.trade_id] = brk

    # Confirmations for trades we never booked (counterparty error or our missed booking).
    for k in range(1, max(1, round(0.01 * n_trades)) + 1):
        inst = rng.choice(instruments)
        td = rng.choice(trade_dates)
        qty, px = _random_trade_economics(rng, inst)
        c = Confirmation(
            confirm_id=f"CX{k:05d}", our_ref=f"T9{k:05d}", trade_date=td,
            settle_date=settlement_date(td, inst.asset_class), isin=inst.isin,
            side=rng.choice(["BUY", "SELL"]), quantity=qty, price=px, currency=inst.currency,
            counterparty=rng.choice(COUNTERPARTIES), account=rng.choice(ACCOUNTS),
            net_amount=net_amount(inst, qty, px, 0.0),
        )
        day.confirmations.append(c)
        day.injected_breaks[c.confirm_id] = "MISSING_INTERNAL"

    # Now damage the DQ trades in our own books.
    for trade in day.trades:
        issue = day.injected_dq.get(trade.trade_id)
        if issue == "INVALID_ISIN":
            last = int(trade.isin[-1])
            trade.isin = trade.isin[:-1] + str((last + 1) % 10)   # wrong check digit
        elif issue == "SETTLE_BEFORE_TRADE":
            trade.settle_date = trade.trade_date - timedelta(days=1)
        elif issue == "NON_POSITIVE_QUANTITY":
            trade.quantity = 0
        elif issue == "UNKNOWN_CURRENCY":
            trade.currency = "XXX"

    # 4) Custodian settlement report for trades due on or before as_of ---------
    for trade in day.trades:
        if trade.settle_date > as_of or trade.trade_id in day.injected_dq:
            continue
        if trade.trade_id in day.injected_breaks and day.injected_breaks[trade.trade_id] not in (
            "MISSING_REFERENCE", "PRICE_WITHIN_TOLERANCE"
        ):
            day.custody.append(CustodySettlement(trade.trade_id, False, None,
                                                 "Trade not matched with counterparty"))
        elif rng.random() < SETTLEMENT_FAIL_RATE:
            day.custody.append(CustodySettlement(trade.trade_id, False, None, rng.choice(FAIL_REASONS)))
        else:
            day.custody.append(CustodySettlement(trade.trade_id, True, trade.settle_date))

    return day
