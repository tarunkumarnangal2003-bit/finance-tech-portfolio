# Project Master Plan

Owner: Tarun Kumar · Last updated: 2026-12-17 · Status: Phase 1 in progress

## 1. Positioning

**Core thesis:** an operator who understands both the plumbing and the finance. That means
technical troubleshooting and incident escalation, accounting education, securities studies and
working Python/SQL, applied to capital-markets workflows.

That intersection maps most directly to the **near-term roles** (tracks 1–5). The research,
portfolio and quant tracks (6–15) are longer-term and need deeper evidence, built later and
more slowly.

| Track | Near-term fit | Evidence the portfolio must show | Projects |
|---|---|---|---|
| 1. Capital Markets Application / Production Support | **Strongest** | incident handling, monitoring, SQL triage, runbooks | P1, P2 |
| 2. Electronic Trading / Trading Tech Support | Strong | order/trade lifecycle, latency/data feeds, alerting | P2, P1 |
| 3. Trade Support / Middle Office | Strong | reconciliation, settlement, breaks, aging | **P1** |
| 4. Capital Markets Business Systems Analyst | Strong | requirements, data models, process maps | P1, P6 docs |
| 5. FinTech / Financial Data Analyst | Strong | pipelines, validation, dashboards | P6, P2 |
| 6. Investment / Equity Research | Medium | statements, DCF, comps, written thesis | P3 |
| 7. Portfolio / Pension Investment Analyst | Medium | allocation, attribution, duration, liabilities | P4 |
| 8. Market / Investment Risk | Medium | volatility, VaR, drawdown, stress tests | P4, P5 |
| 9–15. Quant / PE / IB | Long-term | rigorous research, formal maths, credentials | P5, P3 (later) |

Honest gaps a reviewer will notice, and the plan for each:
- **No university degree.** Many analyst postings ask for one. The projects plus completed securities education
  (CSC and CPH), with CIM or CFA Level I as a possible next step, are the counterweight.
- **No capital-markets employment yet.** Every project is labelled simulated or educational. Your
  real professional evidence is incident handling, escalation, client operations and documentation.
- **Quant roles** usually require graduate-level maths. Treat P5 as evidence of rigour and good
  research practice, not as a claim to be a quant.

## 2. Architecture decisions

### 2.1 One monorepo (decided)

One repository, `finance-tech-portfolio`, holds the website and all six projects.

- One story for a reviewer: a single link, one README that tours everything.
- One CI pipeline, one set of conventions, one place to keep the docs current.
- Projects stay **independent inside the monorepo**. Each has its own `pyproject.toml`, tests and
  README, so any one can be split into its own repository later without rewriting.
- Revisit if a project needs separate access control, release cadence or a large dataset history.

**Repository name:** renamed from `finance-tech-portfolio.` to `finance-tech-portfolio` on 2026-12-17
(approved by Tarun). GitHub redirects the old URL.

### 2.2 Changes to the proposed folder structure

| Proposed | Decision | Why |
|---|---|---|
| `apps/portfolio-website/` | **kept** | |
| `projects/<six>/` | **kept**, created one at a time | rule: no empty scaffolding |
| `shared/financial-calculations` etc. | **deferred** until a second project needs the same code (expected with P4/P5 returns and risk metrics) | shared code nobody uses yet is speculation |
| top-level `tests/` | **removed** | tests live next to the code they test (`projects/*/tests`), so each project runs on its own |
| `docs/` | **kept**: `architecture/`, `methodologies/`, `learning/` | |

### 2.3 Technology choices

| Need | Choice | Why | Rejected or deferred |
|---|---|---|---|
| Website | **Next.js (App Router) + React + TypeScript, static export** | industry-standard, typed, deploys free on Vercel, static pages load fast and have nothing to hack | a server-rendered Next.js app: no runtime data needed yet |
| Styling | **CSS design tokens (custom properties) in one global stylesheet** | a small, explicit design system you can read; no build plugin | Tailwind: fine, but adds config without benefit at this size |
| Charts | **Hand-built SVG chart components** | data is static and small; zero dependencies, full accessibility control | Recharts or visx when P4/P5 need zoom or brushing |
| Project analytics | **Python 3.10+**, standard library first; pandas/NumPy/SciPy/statsmodels where the maths needs them | P1 needs only `sqlite3` and `dataclasses`; libraries arrive when they earn their place | |
| Databases | **SQLite** locally and in tests → **PostgreSQL** as hosted target (Docker Compose); **DuckDB** for P5/P6 analytics | runs with zero setup; SQL kept portable | a hosted Postgres before there's a hosted app |
| Live demos | **Static results on the website** (exported JSON from real runs); optional **Streamlit** apps for local or interactive use | no Python server to pay for, secure or keep warm | FastAPI until P6 actually serves data |
| Quality | **pytest**, **GitHub Actions** CI (Python tests + website build) | every push proves the code still works | |
| Containers | **Docker** only for the PostgreSQL integration (P1 roadmap, P6) | justified by a real dependency | Dockerising the static site |

### 2.4 Data flow (how the website stays honest)

```
projects/<p>/ (Python engine, simulated or public data)
      │  python -m <pkg> export
      ▼
apps/portfolio-website/data/*.json   ← committed, reproducible (seeded)
      │  next build (static export)
      ▼
Vercel (static hosting)
```

The website never hard-codes a financial number. Every figure comes from an exported run. The
exporter writes the data source and disclaimer into every file.

## 3. Build order (changed from the brief, and why)

| # | Project | Reason for this position |
|---|---|---|
| 1 | P1 Trade Operations & Reconciliation | closest to your near-term roles; started |
| 2 | P2 Market Monitoring & Incident Analytics | turns your real incident and escalation experience into capital-markets evidence |
| 3 | **P6 Financial Data Engineering** (moved up) | builds the clean historical data store that P4 and P5 need; avoids writing three ingestion layers |
| 4 | P3 Equity Research & Valuation | independent of the others; written research takes calendar time |
| 5 | P4 Pension Portfolio Analytics | reuses P6 data and shared return and risk functions |
| 6 | P5 Quantitative Research Engine | most demanding; benefits from everything before it |

## 4. Phases

**Phase 0 — Audit & architecture** ✅ (2026-12-17)

**Phase 1 — Website foundation + P1** (in progress)
- [x] P1 engine reviewed, tested (61 tests), CLI, JSON export, methodology doc
- [x] Website: design system, layout, all 9 pages (honest placeholders for unbuilt projects)
- [x] P1 case-study page driven by real exported results
- [ ] **You:** run P1 and the site locally; work through `docs/learning/01-*.md`
- [ ] **You:** provide the correct LinkedIn URL and an updated, accurate résumé PDF
- [ ] P1: PostgreSQL via Docker Compose; Streamlit explorer; multi-day break aging

**Phase 2 — P2 Market Monitoring & Incident Analytics** ✅ built 2026-12-17 (items 1–5, 7 done; 6 real-data mode = roadmap)
Folder `projects/market-monitoring/`, package `mktmon`, same pattern as P1 (stdlib + sqlite, tests, CLI, JSON export).
1. Simulated price feed for the P1 security master, with injected faults and an answer key:
   gaps (missing bars), stale prices (unchanged N intervals), spikes (|return| > k·σ), late
   timestamps, duplicate ticks, API errors and timeouts.
2. Validation rules → alerts; alerts grouped into incidents (one root cause, many alerts).
3. Incident log with a root-cause taxonomy (SOURCE_OUTAGE, STALE_FEED, BAD_TICK, CLOCK_SKEW,
   DUPLICATE, NETWORK) and severity.
4. SLA metrics: MTTD (fault → first alert) and MTTR (first alert → resolved), coverage %.
5. Tests: every injected fault detected with the right root cause; no alert on clean data.
6. Optional real-data mode: Bank of Canada Valet API (daily FX/rates), monitored for gaps.
7. Website case study page, same 13 sections, fed by `data/market-monitoring-run.json`.
Feed simulator plus real public data (Bank of Canada Valet API), validation rules, gap and stale-price
detection, incident log with root-cause taxonomy, SLA metrics (MTTD, MTTR), runbook docs.

**Phase 3 — P6 Data Engineering** — **done 2026-12-17** (live, refreshed every weekday)
Licensed public sources only (Bank of Canada, FRED, SEC EDGAR). ETL to DuckDB/Postgres, schema
validation, idempotent loads, logging, data-quality reports, scheduled GitHub Actions refresh.

**Phase 4 — P3 Equity Research**
One company, chosen together, from SEDAR+/EDGAR filings. Three-statement history, drivers-based
forecast, WACC, DCF, comps, sensitivities, a written report with citations and clear separation
of history from estimates.

**Phase 5 — P4 Pension Analytics** · **Phase 6 — P5 Quant Research**: detailed plans are written
when the previous phase ends.

**Before any public release** (requires your explicit approval): see the checklist in §6.

## 5. Data and licensing rules

- No scraping of sites whose terms forbid it. **No `yfinance`/Yahoo data on the public site.**
- Preferred sources: Bank of Canada Valet API, FRED (check each series' copyright note), SEC
  EDGAR, SEDAR+ filings (cite the document), company investor-relations PDFs.
- Simulated data is always labelled, and identifiers carry a `SIM` prefix.
- No real employer data, client data, tickets or screenshots from work, ever.

## 6. Pre-publication checklist

- [ ] No secrets: `git log -p | grep -iE "key|token|password|secret"` clean; `.env` ignored
- [ ] Personal info: email only. No phone number or home address on the public site
- [ ] Every claim on the site is true today (education status, employment, skill levels)
- [ ] Every project page says simulated or educational where it is
- [ ] Data licences permit display
- [ ] All tests and the site build pass in CI
- [ ] No broken links (`npx linkinator` against the built site)
- [ ] Lighthouse: accessibility ≥ 95, performance ≥ 90
- [ ] You have read every page

## 7. Learning plan

Each phase ships with a walkthrough in `docs/learning/` that explains the finance, the code and
the "why", plus exercises. Skill levels on the website move from *Learning* to *Demonstrated* only
when a merged project shows the skill. *Independently proficient* means you completed exercises
without help and can explain the code in an interview.
