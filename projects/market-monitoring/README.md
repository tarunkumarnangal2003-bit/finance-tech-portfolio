# Project 2 — Market Data Monitoring & Incident Analytics

> **Simulated data only.** Prices, symbols (`SIM.` prefix), faults and resolution times are generated.
> Portfolio project, not a production monitoring system of any institution.

## The business problem

Trading, pricing and risk systems consume market data every second. When a feed silently freezes,
drops messages or prints a bad tick, downstream systems keep running on **wrong** numbers. A
market-data or application-support analyst has to detect the problem before users do, find the root
cause, and record the incident with service-level metrics.

## What it does

```
simulated 1-minute feed (8 symbols, with injected faults)
  -> validation rules -> alerts -> incidents (root cause, severity) -> SQL + audit log -> SLA report
```

| Rule | Fires when | Root cause | Severity |
|---|---|---|---|
| GAP | ≥ 2 consecutive bars missing | FEED_GAP | Medium |
| STALE | ≥ 10 identical consecutive prices | STALE_FEED | High |
| SPIKE | ±3% move in one minute **and** an equal move straight back | BAD_TICK | High |
| DUPLICATE | same minute delivered twice | DUPLICATE_DATA | Low |
| LATE | arrival > 2 minutes after bar time | LATENCY | Medium |
| API_ERROR | vendor API errors; absorbs every overlapping gap | SOURCE_OUTAGE | High |

**Why stale and bad ticks rank above gaps:** missing data is noticed, but wrong data is silently used.

**Grouping:** during an outage all 8 symbols gap at once. The engine opens **one** SOURCE_OUTAGE
incident with 9 alerts attached, not 8 tickets. That is how a support desk avoids alert storms.

**Metrics:** time to detect = first alert − fault start. Time to resolve = resolution − first alert.
MTTD and MTTR are averages. Resolution times are **simulated** (fixed handling time per cause plus noise).

## Results

- Default run: **10/10 injected faults detected with the correct root cause, 0 false incidents.**
- Stress test: same result on **500 different seeds**.
- A genuine price jump that stays (re-pricing) is correctly **not** flagged as a bad tick (tested).

## Run it

```bash
cd projects/market-monitoring
pip install -e ".[dev]"
python -m mktmon report
python -m mktmon export ../../apps/portfolio-website/data/market-monitoring-run.json
pytest -q
```

## Limitations

- One simulated session with non-overlapping faults. Real incidents overlap and cascade.
- Fixed thresholds. Production systems tune them per instrument and per time of day.
- No market-hours calendar, halts or auctions (a halt would look like a stale feed).
- Resolution times are simulated, not measured.

## Roadmap

- [ ] Real-data mode: Bank of Canada Valet API (daily FX), monitored for gaps and staleness
- [ ] Notifications (email or webhook) on HIGH incidents
- [ ] Runbook per root cause in `docs/`
