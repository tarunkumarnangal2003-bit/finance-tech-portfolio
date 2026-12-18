"""Settlement-date and accrued-interest tests, each checked against a hand calculation."""

from datetime import date

import pytest

from tradeops.conventions import (
    accrued_interest,
    add_business_days,
    add_months,
    days_30_360,
    previous_coupon_date,
    settlement_date,
)


def test_t_plus_1_skips_the_weekend():
    friday = date(2026, 12, 11)
    assert settlement_date(friday, "EQUITY") == date(2026, 12, 14)   # Monday


def test_t_plus_1_midweek():
    assert settlement_date(date(2026, 12, 15), "FIXED_INCOME") == date(2026, 12, 16)


def test_add_business_days_zero_is_same_day():
    assert add_business_days(date(2026, 12, 15), 0) == date(2026, 12, 15)


def test_add_months_clamps_to_month_end():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2026, 3, 15), -6) == date(2025, 9, 15)


def test_previous_coupon_date_semi_annual():
    # Bond maturing 1 Jun 2030 pays 1 Jun and 1 Dec.
    assert previous_coupon_date(date(2030, 6, 1), date(2026, 12, 16), 2) == date(2026, 12, 1)
    assert previous_coupon_date(date(2030, 6, 1), date(2026, 11, 30), 2) == date(2026, 6, 1)


def test_30_360_day_count():
    # 15 Mar -> 15 Sep is exactly 6 months = 180 days under 30/360
    assert days_30_360(date(2026, 3, 15), date(2026, 9, 15)) == 180
    # 31st is treated as the 30th
    assert days_30_360(date(2026, 1, 31), date(2026, 3, 31)) == 60


def test_accrued_interest_act_365f_by_hand():
    # Last coupon 1 Jun 2026, settle 13 Aug 2026 -> 73 actual days.
    # 1,000,000 * 0.04 * 73 / 365 = 8,000.00
    ai = accrued_interest(1_000_000, 0.04, date(2030, 6, 1), date(2026, 8, 13), 2, "ACT/365F")
    assert ai == pytest.approx(8_000.00)


def test_accrued_interest_30_360_by_hand():
    # Last coupon 15 Sep 2026, settle 15 Dec 2026 -> 90 days (30/360).
    # 500,000 * 0.05 * 90 / 360 = 6,250.00
    ai = accrued_interest(500_000, 0.05, date(2031, 3, 15), date(2026, 12, 15), 2, "30/360")
    assert ai == pytest.approx(6_250.00)


def test_accrued_interest_is_zero_on_coupon_date():
    assert accrued_interest(1_000_000, 0.04, date(2030, 6, 1), date(2026, 12, 1)) == 0.0


def test_unknown_day_count_raises():
    with pytest.raises(ValueError):
        accrued_interest(1_000, 0.05, date(2030, 6, 1), date(2026, 12, 15), 2, "ACT/ACT")
