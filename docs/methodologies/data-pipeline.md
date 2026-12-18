# Methodology — Financial Data Pipeline (Project 3)

- **Idempotency:** `INSERT ... ON CONFLICT (series_id, obs_date) DO UPDATE`. Loading the same response twice
  changes nothing. A revised value (Valet flags it with `"r": 1`) updates the row in place and is counted.
- **Atomicity:** all writes for a run are inside one transaction. On error the run is marked FAILED in
  `load_runs` and no partial data remains.
- **Retries:** up to 3 attempts with 2 s, 4 s backoff and a 20 s timeout, on network errors, timeouts,
  malformed JSON or an unexpected response structure.
- **Range bands:** FX 0.8–2.5 (GBP 1.0–3.0) CAD; rates −1% to 20%. Deliberately wide, aimed at unit and
  parsing errors, not market moves.
- **Jump limits:** FX relative 3% per day; rates absolute 0.50 percentage points per day.
- **Gaps:** count weekdays strictly between consecutive observations. More than 3 is a warning (holidays
  explain 1–2).
- **Curve slope on the website:** 10-year yield − 2-year yield, shown in basis points (1 bp = 0.01%).
