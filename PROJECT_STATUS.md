# Project Status

Newest first. Each entry: what changed, what was verified, what's next.

## 2026-12-17 — Phase 3: Financial Data Engineering Pipeline (Project 3) live

- Built `projects/financial-data-engineering` (`findata`): Bank of Canada Valet API → validation → idempotent SQL upsert
  in one transaction → range, duplicate, freshness, gap and jump checks → website JSON only if there are no FAIL results. 14 offline tests.
- `data-refresh.yml`: weekdays 22:17 UTC, commits refreshed data and redeploys Pages. First live run: 3,005 rows,
  0 rejected, 0 FAIL, 0 WARN (as of 2026-12-18).
- Website: `/projects/data-engineering/` with new `LineChart` component; Bank of Canada attribution, non-endorsement
  and indicative-FX notes shown. Verified live in Chrome.
- Note: commits pushed by the data bot do not trigger CI (GitHub token rule); the Pages build still type-checks and builds the site.
- Next: Project 4 — Equity research (public filings, valuation model).

## 2026-12-17 (late) — Publication approved by Tarun

- Pre-publication checks passed (full-history scan: no keys, phone or address; claims reviewed).
- `main` now contains Phases 1–2 + résumé. GitHub Pages deploy workflow added (`.github/workflows/pages.yml`).
- Repo is **public** (Tarun verified GitHub's emailed code). Pages source = GitHub Actions.
- **Live:** https://tarunkumarnangal2003-bit.github.io/finance-tech-portfolio/. All 12 pages and the
  résumé PDF return 200 (checked in browser). Every push to `main` redeploys automatically.
- Next: Phase 3, the Financial Data Engineering pipeline.

## 2026-12-17 (night) — Phase 2 built: Market Data Monitoring (branch `phase-2-market-monitoring`)

- `projects/market-monitoring/` (`mktmon`): simulated 1-minute feed (8 symbols, 390 minutes) with injected
  gaps, stale prices, bad ticks, duplicates, latency and a vendor outage; 6 detection rules; incident
  grouping (an outage = one incident, not 8); root cause, severity, MTTD/MTTR; SQLite + audit log; CLI; JSON export.
- **Verified:** 18 tests pass; 10/10 faults detected, 0 false incidents; stress run over **500 seeds: zero misses,
  zero false incidents**. A genuine price jump that holds is not flagged (tested).
- Website: case-study page `/projects/market-monitoring/`, project marked Built, new skill row. Type-checked,
  rendered and screenshotted at 1280px and 390px.
- CI: new Project 2 job (tests + export freshness).
- Next: Phase 3, the Financial Data Engineering pipeline (see master plan). 

## 2026-12-17 (later) — Repo renamed, profile details updated

- Repository renamed `finance-tech-portfolio.` → **`finance-tech-portfolio`** (approved by Tarun; still private).
- Tarun confirmed **CSC and CPH are both completed**. Site, skills and CLAUDE.md updated.
- LinkedIn: Tarun sent a feed URL (`/feed/foryou/`), which is not a profile. Used the profile URL from his
  earlier job-search profile, `linkedin.com/in/tarun-kumar-095800259`. **Tarun to confirm it opens his profile.**
- Project 1 run on his behalf; output shared in chat.

## 2026-12-17 — Phase 0 complete, Phase 1 foundation built (branch `phase-1-foundation`)

**Audit**
- GitHub account `tarunkumarnangal2003-bit`, one private repo `finance-tech-portfolio.`, with one
  commit on `main` (a 2-line README). Push access confirmed.
- Untracked Project 1 code (about 1,100 lines) was found in the working copy. It was reviewed
  line by line and kept: sound design and correct conventions, but it had no tests.

**Built**
- Project 1: 61 pytest tests (ISIN, day counts and accrued interest by hand calculation, every
  matching rule, end-to-end answer-key validation on 3 seeds, failure path, export). The tests found
  and fixed one real gap: a wrong counterparty reference on an economic match was not recorded.
- CLI (`python -m tradeops report | export`), `pyproject.toml`, README, methodology doc.
- Website: design system (dark + light), 10 pages, accessible SVG charts, and a Project 1 case
  study driven entirely by exported run data.
- Governance: master plan (architecture decisions, build order, licensing rules, publication
  checklist), CLAUDE.md, CI workflow, learning walkthrough 1.

**Verified in this environment**
- `pytest`: 61 passed. Export: 76/76 injected breaks found, 0 false positives, 16/16 data issues caught.
- Website: all pages server-rendered with React 19, type-checked with TypeScript strict mode,
  screenshotted at 1280px and 390px in both themes, no broken internal links, no mobile overflow.
- GitHub Actions CI run 50204875817: **both jobs green**. pytest, website data freshness check,
  `npm install`, `tsc` type check with real React types, and `next build` static export.

**Needs Tarun**
- [x] LinkedIn URL confirmed by Tarun (2026-12-17)
- [ ] Public contact email: Tarun delegated. Decide before publishing (dedicated job-search address preferred)
- [ ] Résumé PDF for the download button: Tarun delegated. Next session: build a public version with no phone or home address
- [ ] Dates for the No Frills role
- [ ] Work through `docs/learning/01-project-1-walkthrough.md`

**Next**
- Phase 1 remainder: PostgreSQL via Docker Compose, multi-day break aging, Streamlit explorer.
- Then Phase 2: Market Data Monitoring & Incident Analytics.
