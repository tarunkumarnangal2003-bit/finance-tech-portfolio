# Learning Walkthrough 1 — Trade Reconciliation Engine

Goal: by the end you can run Project 1, explain every step in an interview, and change it yourself.
Work through it in order. Each part ends with exercises, so do them before moving on.

---

## Part A — Set up and run (≈30 min)

1. Install Python 3.12 from python.org (on Windows, tick *Add to PATH*) and Git from git-scm.com.
2. Clone the repository (GitHub will ask you to sign in in the browser):
   ```bash
   git clone https://github.com/tarunkumarnangal2003-bit/finance-tech-portfolio..git
   cd finance-tech-portfolio.
   git checkout phase-1-foundation
   ```
3. Create an isolated environment and install the project:
   ```bash
   cd projects/capital-markets-operations
   python -m venv .venv
   .venv\Scripts\activate          # Windows   (macOS/Linux: source .venv/bin/activate)
   pip install -e ".[dev]"
   ```
   *Why a virtual environment?* It keeps this project's packages separate from everything else
   on your computer, so versions never clash.
4. Run it: `python -m tradeops report`, then `pytest -q`. You should see 61 tests pass.

**Exercise A1.** Run `python -m tradeops report --seed 7`. Which numbers changed and which
didn't? Why are the categories the same but the counterparties different?

---

## Part B — The finance (read before the code)

| Term | Meaning | Where in code |
|---|---|---|
| Trade date (T) | the day the trade is agreed | `Trade.trade_date` |
| Settlement date | the day cash and securities actually move: T+1 business day | `conventions.settlement_date` |
| Confirmation | the counterparty's record of the same trade | `models.Confirmation` |
| Break | any disagreement between our record and theirs | `matching.ReconResult` |
| Accrued interest | coupon earned since the last coupon date, paid by the bond buyer | `conventions.accrued_interest` |
| ISIN | 12-character security identifier with a check digit | `isin.py` |
| Fail | a trade that did not settle on its settlement date | `settlement.py` |

**Worked example: bond cash amount.**
Buy 1,000,000 face of a 4% bond at a price of 99.50, settling 73 days after the last coupon (ACT/365F):
- Clean amount = 1,000,000 × 99.50 / 100 = 995,000.00
- Accrued = 1,000,000 × 0.04 × 73 / 365 = 8,000.00
- Net amount (dirty) = **1,003,000.00**

**Exercise B1.** Same bond, settling 120 days after the last coupon, price 101.25. Compute the
net amount by hand, then check it:
```python
from datetime import date
from tradeops.conventions import accrued_interest
# pick a maturity and settle date that give 120 days, and call the function
```

**Exercise B2.** Why does a *side* mismatch get HIGH severity even on a small trade? Write two
sentences you would say in an interview.

---

## Part C — Read the code in this order

1. `models.py`: the data shapes. Note `@dataclass`: it writes `__init__` for you.
2. `conventions.py`: dates and accrued interest. Read the tests in `tests/test_conventions.py`
   alongside it, because each test is a hand calculation.
3. `isin.py`: string to digits, then the Luhn algorithm.
4. `quality.py`: rules applied before matching. Ask yourself why bad data is quarantined.
5. `matching.py`: the heart. Trace one confirmation through passes 0 → 1 → 2 → 3.
6. `settlement.py` → `engine.py` → `store.py` → `sql/*.sql`: how results reach the database.
7. `simulate.py`: how the answer key is made.

**Exercise C1.** In `matching.py`, find `FIELD_PRIORITY`. If you moved `net_amount` to the
front, which test would fail, and what would an analyst see that is less useful?
Try it, run `pytest -q`, then undo it with `git checkout -- src/tradeops/matching.py`.

---

## Part D — SQL

```bash
python -m tradeops report --db ops.db
sqlite3 ops.db        # or open ops.db in DB Browser for SQLite (free)
```

**Exercise D1.** Write a query for total open break amount by counterparty and currency.
**Exercise D2.** Write a query for the five oldest settlement fails with their fail reason.
**Exercise D3.** Add D2 to `sql/reports.sql` with a `-- name:` line, re-run `report`, and add a
test that the query returns rows.

---

## Part E — Your first change (with Git)

```bash
git checkout -b phase-1-my-first-change
# make a small improvement, e.g. a new data-quality rule: price more than 50% away from the
# instrument's typical range is flagged
pytest -q
git add -A
git commit -m "Add price reasonableness data-quality rule"
git push -u origin phase-1-my-first-change
```
Then open a pull request on GitHub and read your own diff before merging.

**Interview check.** You are ready when you can answer, without notes:
1. What is the difference between a matched trade and a settled trade?
2. Why use a tolerance on price but not on quantity?
3. How do you know the engine is correct?
4. What would change to run this on PostgreSQL?
