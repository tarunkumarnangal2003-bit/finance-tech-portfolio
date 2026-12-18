# CLAUDE.md — working rules for this repository

This file tells an AI assistant (and any human contributor) how to work here.
Read `docs/PROJECT_MASTER_PLAN.md` for the why; this file is the how.

## Non-negotiables

1. **Never invent facts about Tarun.** Source of truth for background: §"Verified background" below.
   No banking employment, no institutional investment experience, no completed credentials that
   are still in progress. Personal investing is never presented as professional experience.
2. **Never invent financial results.** Every number on the website comes from an exported run
   (`apps/portfolio-website/data/*.json`) or a cited public filing.
3. **Label simulated data** everywhere it appears (UI, README, JSON `meta.data_source`).
4. **No secrets or personal contact details in the repo.** Use `.env` (ignored) and
   `apps/portfolio-website/site.config.ts` for public profile links only.
5. **Small, tested steps.** A change to a project is not done until its tests pass.
6. **Ask before**: making the repo public, deploying publicly, renaming or deleting repos or
   branches, force-pushing, or rewriting history.
7. Keep `PROJECT_STATUS.md` and the master plan current at the end of every work session.

## Verified background (as of 2026-12-17)

- Ontario College Diploma, Business Accounting — St. Lawrence College, 2022–Apr 2024
- Canadian Securities Course (CSC): completed. Conduct & Practices Handbook (CPH): completed (confirmed by Tarun 2026-12-17)
- Cisco Networking Fundamentals
- Technical Support & Application Escalation Specialist — oxio (Cogeco), Oct 2025–present
- Bilingual Client Operations & Account Specialist — Cogeco Connexion, Jul 2024–Oct 2025
- Customer Care Representative — Tanya's No Frills, Kingston ON (dates to confirm)
- Tools used at work: Jira, Salesforce. Python, SQL, Excel: being demonstrated through this repo
- Languages: English, French, Hindi, Punjabi

## Repository map

```
apps/portfolio-website/     Next.js static site (TypeScript, global CSS design tokens, SVG charts)
projects/<name>/            one folder per project, each runnable and testable on its own
docs/PROJECT_MASTER_PLAN.md strategy, architecture decisions, roadmap
docs/methodologies/         formulas and assumptions per project
docs/learning/              walkthroughs and exercises
PROJECT_STATUS.md           progress log (newest first)
```

## Commands

```bash
# Project 1
cd projects/capital-markets-operations && pip install -e ".[dev]" && pytest -q
python -m tradeops export ../../apps/portfolio-website/data/trade-ops-run.json

# Website
cd apps/portfolio-website && npm install && npm run dev      # http://localhost:3000
npm run build                                                # static export to out/
```

## Conventions

- Python: standard library first; type hints on public functions; docstrings explain the
  finance, not just the code. Tests sit beside each project in `tests/`.
- SQL in `.sql` files, portable between SQLite and PostgreSQL.
- Website: design tokens live in `app/globals.css`; never hard-code colours in components.
- Commits: imperative mood, one logical change, e.g. `Add settlement aging report`.
- Branches: `phase-N-topic` for work; `main` is only updated through reviewed merges.
