# Portfolio website

Next.js (App Router) + React + TypeScript, exported as a static site (`out/`).

```bash
npm install
npm run dev          # http://localhost:3000
npm run typecheck
npm run build        # writes out/
```

## Structure

| Path | Purpose |
|---|---|
| `site.config.ts` | public links: GitHub, LinkedIn, email, résumé. An empty value hides the link |
| `lib/content.ts` | projects, statuses, skills and evidence: the single source of truth |
| `data/*.json` | exported results from project engines. **Never edit by hand** |
| `app/globals.css` | design tokens (colours, type, spacing) and component styles |
| `components/` | header, cards, stats, accessible SVG bar chart, area-page template |
| `app/**/page.tsx` | one file per page |

## Updating project data

```bash
cd ../../projects/capital-markets-operations
python -m tradeops export ../../apps/portfolio-website/data/trade-ops-run.json
```
CI fails if the committed JSON differs from what the engine produces.

## Adding your résumé

Save the PDF as `public/Tarun-Kumar-Resume.pdf` and set `resumePath: "/Tarun-Kumar-Resume.pdf"` in
`site.config.ts`. Do not put a phone number or home address in a public résumé.

## Deployment (after approval only)

Vercel: import the GitHub repository, set **Root Directory** to `apps/portfolio-website`, and keep
the framework preset Next.js. Every push then builds a preview, and `main` becomes the live site.
