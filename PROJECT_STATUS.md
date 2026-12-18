# Project Status

Newest first. Each entry: what changed, what was verified, what's next.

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
- **Not yet verified:** `next build` itself. This environment cannot download npm packages. The CI
  workflow runs `npm install && npm run typecheck && npm run build` on GitHub. Check the first run.

**Needs Tarun**
- [ ] Correct LinkedIn profile URL → `apps/portfolio-website/site.config.ts`
- [ ] Public contact email (consider a dedicated job-search address)
- [ ] Updated résumé PDF with accurate CSC/CPH status
- [ ] Dates for the No Frills role
- [ ] Approve renaming the repo to `finance-tech-portfolio` (no trailing period)
- [ ] Work through `docs/learning/01-project-1-walkthrough.md`

**Next**
- Check the first CI run on GitHub; fix anything `next build` reports.
- Phase 1 remainder: PostgreSQL via Docker Compose, multi-day break aging, Streamlit explorer.
- Then Phase 2: Market Data Monitoring & Incident Analytics.
