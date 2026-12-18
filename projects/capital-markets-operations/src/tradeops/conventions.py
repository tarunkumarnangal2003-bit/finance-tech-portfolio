"""Market conventions: settlement dates and bond accrued interest.

Simplifications (documented on purpose, so they can be defended in an interview):
- Business days are Monday-Friday only. Real systems also skip exchange and
  bank holidays using a holiday calendar.
- Settlement cycles follow the North American move to T+1 for equities,
  long-term debt and listed options (May 2024). Always confirm the cycle for
  a specific market and instrument before relying on it.
"""

from datetime import date, timedelta

# Number of business days between trade date and settlement date, by asset class.
SETTLEMENT_CYCLE_DAYS = {
    "EQUITY": 1,
    "FIXED_INCOME": 1,
    "DERIVATIVE": 1,  # listed equity options: premium settles T+1
}


def add_business_days(start: date, days: int) -> date:
    """Move forward `days` weekdays from `start` (weekends skipped, no holidays)."""
    current = start
    remaining = days
    while remaining > 0:
        current += timedelta(days=1)
        if current.weekday() < 5:  # 0=Mon ... 4=Fri
            remaining -= 1
    return current


def settlement_date(trade_date: date, asset_class: str) -> date:
    """Contractual settlement date for a trade (T+N business days)."""
    return add_business_days(trade_date, SETTLEMENT_CYCLE_DAYS[asset_class])


def add_months(d: date, months: int) -> date:
    """Shift a date by whole months, clamping the day to the month's length."""
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    # Last day of the target month: first day of the next month minus one day.
    next_month_first = date(year + (month // 12), month % 12 + 1, 1)
    last_day = (next_month_first - timedelta(days=1)).day
    return date(year, month, min(d.day, last_day))


def previous_coupon_date(maturity: date, settle: date, frequency: int) -> date:
    """Most recent coupon date on or before `settle`.

    Coupons are paid every 12/frequency months, counted back from maturity.
    """
    step = 12 // frequency
    coupon = maturity
    n = 0
    while coupon > settle:
        n += 1
        coupon = add_months(maturity, -step * n)
    return coupon


def days_30_360(start: date, end: date) -> int:
    """Day count under the 30/360 (US bond basis) convention."""
    d1 = min(start.day, 30)
    d2 = end.day
    if d2 == 31 and d1 == 30:
        d2 = 30
    return 360 * (end.year - start.year) + 30 * (end.month - start.month) + (d2 - d1)


def accrued_interest(
    face: float,
    coupon_rate: float,
    maturity: date,
    settle: date,
    frequency: int = 2,
    day_count: str = "ACT/365F",
) -> float:
    """Interest the buyer owes the seller for the part of the coupon period already elapsed.

    ACT/365F (used for Canadian bonds):  face * coupon_rate * actual_days / 365
    30/360   (US corporate bonds):       face * coupon_rate * days_30_360 / 360

    Example: $1,000,000 face, 4% coupon, 73 actual days since last coupon, ACT/365F
             1,000,000 * 0.04 * 73 / 365 = $8,000.00
    """
    last_coupon = previous_coupon_date(maturity, settle, frequency)
    if day_count == "ACT/365F":
        days = (settle - last_coupon).days
        return round(face * coupon_rate * days / 365, 2)
    if day_count == "30/360":
        days = days_30_360(last_coupon, settle)
        return round(face * coupon_rate * days / 360, 2)
    raise ValueError(f"Unsupported day count convention: {day_count}")
