# Project 3 — Financial Data Engineering Pipeline

> **Real public data.** Source: Bank of Canada Valet API, reused under the
> [Bank of Canada terms](https://www.bankofcanada.ca/terms/) with attribution. Not endorsed by the Bank of Canada.
> Exchange rates are indicative only.

## Problem

Analysts copy rates into spreadsheets by hand: slow, error-prone, unauditable. This pipeline does it the same way
every weekday, records every run, and refuses to publish data that fails validation.

## Flow

```
Valet API (retries, timeout, format check) -> tidy rows (bad values rejected with reasons)
  -> idempotent upsert into SQL (key: series, date) -> quality checks -> website JSON (only if no FAIL)
```

Series: USD/CAD, EUR/CAD, GBP/CAD, policy rate (V39079), 2- and 10-year GoC benchmark yields.

| Check | Catches | Level |
|---|---|---|
| range | unit errors (1447 vs 1.447) | FAIL |
| duplicates | same series and date twice | FAIL |
| freshness | latest > 5 days old | WARN |
| gaps | > 3 weekdays missing in a row | WARN |
| jumps | > 3% one-day FX move, > 0.50 pts rate move | WARN |

## Automation

`.github/workflows/data-refresh.yml` runs weekdays at 22:17 UTC, after the Bank publishes. It commits the refreshed
JSON and triggers the website deploy. A FAIL check exits non-zero, so bad data never reaches the site.

## Run it

```bash
cd projects/financial-data-engineering
pip install -e ".[dev]"
python -m findata run --db findata.db --export out.json     # needs internet
pytest -q                                                   # offline, 14 tests
```

## Limitations

Single source, fixed thresholds, database rebuilt each run (persistent Postgres is on the roadmap).
