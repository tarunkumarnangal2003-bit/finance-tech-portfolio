# Methodology — Trade Reconciliation (Project 1)

This document lists every formula, rule and assumption behind Project 1 so each can be defended in
an interview. All data is simulated.

## 1. Settlement date

`settle_date = trade_date + N business days`, with N = 1 for equities, long-term debt and
listed options. Canada and the US moved these instruments from T+2 to T+1 in May 2024.

Assumption: business days are Monday to Friday. A production system uses an exchange and
settlement-agent holiday calendar per market.

## 2. Cash amount (net amount)

| Asset class | Formula | Note |
|---|---|---|
| Equity | `quantity × price` | fees ignored |
| Bond | `face × clean price / 100 + accrued interest` | bonds are quoted per 100 of face value |
| Listed option | `contracts × premium × multiplier` | multiplier 100 for standard equity options |

## 3. Bond accrued interest

The buyer pays the seller the coupon earned since the last coupon date.

- **ACT/365F** (used here for Canadian bonds): `face × coupon × actual_days / 365`
- **30/360** (US corporate bonds): `face × coupon × days_30_360 / 360`, where each month counts
  as 30 days and a 31st becomes the 30th.

Worked example (tested): face 1,000,000, coupon 4%, 73 days, ACT/365F gives
1,000,000 × 0.04 × 73 / 365 = **8,000.00**.

Simplification: real Canadian conventions have extra rules for a full coupon period and for
ex-coupon periods. Those are not modelled.

## 4. ISIN check digit

ISO 6166: 2-letter country, 9-character national ID, 1 check digit. Letters become numbers
(A = 10 … Z = 35), then the Luhn algorithm runs on the digit string. Tested against published
ISINs (`US0378331005`).

## 5. Matching tolerances

- Price agrees if `|p_cpty − p_ours| / p_ours ≤ 1 bp` (0.01%).
- Cash agrees if `|a_cpty − a_ours| ≤ max(1.00, 1 bp × a_ours)`.
- All other fields must match exactly.

Why a tolerance: two systems that each round to a different number of decimal places must not
create false breaks. Why it is small: a real 1% price error must never be hidden.

## 6. Root-cause priority

When several fields differ, the category is the first in this order:
`side > quantity > price > settle_date > account > net_amount`. A quantity error causes an
amount error, so reporting "amount mismatch" would send the analyst after the wrong problem.

## 7. Severity

`HIGH` if side mismatch or |amount| ≥ CAD 1,000,000 equivalent; `MEDIUM` if ≥ CAD 100,000;
else `LOW`. USD amounts are converted at one fixed illustrative rate (1.37), used for
ranking only.

## 8. Data quality before matching

Trades failing any rule (invalid ISIN, unknown instrument, settle before trade, non-positive
quantity or price, invalid side, unknown or inconsistent currency) are **quarantined**. Their
confirmations are reported as `BLOCKED_BY_DATA_QUALITY`. Without quarantine, a corrupted
identifier would surface as a misleading "missing trade" break.

## 9. Validation approach

The simulator records every break and data-quality issue it injects (the answer key). The test
suite runs the engine on three different seeds and requires:

1. every injected break found with the correct category,
2. zero false positives,
3. every confirmation and clean trade accounted for in the output,
4. control cases (missing reference, price within tolerance) still match.

## 10. Known limitations

Listed in the project README. The most important: break rates are deliberately elevated, so
match-rate figures describe the test data, not real-world operations.
