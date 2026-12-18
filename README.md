# Finance & Technology Portfolio — Tarun Kumar

**Live site:** https://tarunkumarnangal2003-bit.github.io/finance-tech-portfolio/

Tested projects at the intersection of **capital-markets operations** and **financial technology**:
how trades, market data and financial information move through systems, where they break, and how
to find, explain and fix the breaks.

> All projects use **simulated or public data** and say so. They are personal portfolio projects,
> not production systems of any institution, and nothing here is investment advice.

## Projects

| # | Project | Status | Shows |
|---|---|---|---|
| 1 | [Trade Operations & Reconciliation Engine](projects/capital-markets-operations/) | **Built** · 61 tests | trade lifecycle, T+1 settlement, matching, breaks, SQL reporting, audit log |
| 2 | [Market Data Monitoring & Incident Analytics](projects/market-monitoring/) | **Built** · 18 tests | feed monitoring, data validation, incident root cause, MTTD/MTTR |
| 3 | [Financial Data Engineering Pipeline](projects/financial-data-engineering/) | **Built** · 14 tests · live daily | Bank of Canada API, ETL, idempotent SQL loads, data-quality gates, scheduled refresh |
| 4 | Equity Research & Valuation | Planned | statements, forecasting, WACC, DCF, comparables, written thesis |
| 5 | Pension Portfolio Analytics | Planned | allocation, attribution, drawdown, duration, liabilities |
| 6 | Quantitative Research Engine | Planned | bias-controlled backtesting, costs, out-of-sample testing |

Projects are built one at a time. Order and reasoning: [`docs/PROJECT_MASTER_PLAN.md`](docs/PROJECT_MASTER_PLAN.md).

## Repository layout

```
apps/portfolio-website/   Next.js static website (TypeScript)
projects/                 one self-contained folder per project, each with its own tests
docs/                     master plan, methodologies (formulas & assumptions), learning guides
PROJECT_STATUS.md         progress log
```

## Quick start

```bash
# Project 1
cd projects/capital-markets-operations
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m tradeops report
pytest -q

# Website
cd apps/portfolio-website
npm install && npm run dev
```

CI runs every project's tests and the website build on each push.
