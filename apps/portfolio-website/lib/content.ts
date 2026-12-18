/**
 * Single source of truth for projects and skills shown on the site.
 * Status must reflect the repository today: "built" only when the code is merged and tested.
 */

export type Status = "built" | "in-progress" | "planned";

export interface Project {
  slug: string;
  number: number;
  title: string;
  area: "capital-markets" | "investment-research" | "quantitative-research" | "portfolio-analytics" | "financial-technology";
  status: Status;
  summary: string;
  problem: string;
  stack: string[];
  href?: string;            // case-study page, only when built
}

export const projects: Project[] = [
  {
    slug: "trade-reconciliation",
    number: 1,
    title: "Trade Operations & Reconciliation Engine",
    area: "capital-markets",
    status: "built",
    summary:
      "Matches internal trade bookings against counterparty confirmations across equities, bonds and listed options, then checks settlement, categorises every break and keeps an audit trail.",
    problem: "Unreconciled trades fail to settle. Operations teams need every break found, explained and prioritised daily.",
    stack: ["Python", "SQL", "SQLite → PostgreSQL", "pytest"],
    href: "/projects/trade-reconciliation/",
  },
  {
    slug: "market-monitoring",
    number: 2,
    title: "Market Data Monitoring & Incident Analytics",
    area: "capital-markets",
    status: "built",
    summary:
      "Monitors a one-minute market-data feed for gaps, stale prices, bad ticks, duplicates, latency and vendor outages; groups alerts into incidents with root causes and reports time to detect and resolve.",
    problem: "Bad or late market data silently corrupts pricing, risk and trading. Support teams must detect it before users do.",
    stack: ["Python", "SQL", "pytest"],
    href: "/projects/market-monitoring/",
  },
  {
    slug: "data-engineering",
    number: 3,
    title: "Financial Data Engineering Pipeline",
    area: "financial-technology",
    status: "built",
    summary:
      "Pulls real Bank of Canada exchange-rate and interest-rate data every weekday, validates it, loads it idempotently into SQL, and publishes only when every quality check passes.",
    problem: "Every analysis is only as good as its data. Repeatable, validated ingestion is the foundation for research and risk.",
    stack: ["Python", "SQL", "GitHub Actions", "Bank of Canada API"],
    href: "/projects/data-engineering/",
  },
  {
    slug: "equity-research",
    number: 4,
    title: "Equity Research & Valuation",
    area: "investment-research",
    status: "planned",
    summary:
      "Company analysis from public filings: historical statements, driver-based forecast, WACC, DCF, comparables, sensitivities and a written thesis with cited sources.",
    problem: "Is the market price justified by the cash flows the business can plausibly generate?",
    stack: ["Python", "pandas", "SEDAR+ / EDGAR filings"],
  },
  {
    slug: "pension-analytics",
    number: 5,
    title: "Pension Portfolio Analytics",
    area: "portfolio-analytics",
    status: "planned",
    summary:
      "A hypothetical pension portfolio: allocation, rebalancing, benchmark-relative return, drawdown, duration exposure and liability-aware scenarios.",
    problem: "A pension's goal is paying future liabilities, not maximising return. Risk must be measured against that goal.",
    stack: ["Python", "NumPy", "pandas"],
  },
  {
    slug: "quant-research",
    number: 6,
    title: "Quantitative Research Engine",
    area: "quantitative-research",
    status: "planned",
    summary:
      "Backtesting framework with explicit look-ahead and survivorship-bias controls, transaction costs, out-of-sample testing and risk-adjusted metrics.",
    problem: "Most backtests look good because of hidden biases. The engine's job is to make those biases impossible or visible.",
    stack: ["Python", "NumPy", "SciPy", "statsmodels"],
  },
];

export type Level = "professional" | "proficient" | "demonstrated" | "learning";

export const levelLabels: Record<Level, string> = {
  professional: "Professionally experienced",
  proficient: "Independently proficient",
  demonstrated: "Demonstrated in projects",
  learning: "Learning",
};

export interface Skill {
  name: string;
  level: Level;
  evidence: string;
}

/** Levels are deliberately conservative. Move one up only when the evidence column can prove it. */
export const skillGroups: { group: string; skills: Skill[] }[] = [
  {
    group: "Operations & support",
    skills: [
      { name: "Technical troubleshooting & root-cause diagnosis", level: "professional", evidence: "oxio / Cogeco, 2024–present" },
      { name: "Incident escalation & SLA-bound queues", level: "professional", evidence: "Tier-3 escalation with structured reproduction logs" },
      { name: "Monitoring rules, incident root cause & MTTD/MTTR", level: "demonstrated", evidence: "Project 2" },
      { name: "Ticketing & CRM (Jira, Salesforce)", level: "professional", evidence: "Daily use in current and previous role" },
      { name: "Process documentation & knowledge base", level: "professional", evidence: "SOP and knowledge-base updates at Cogeco" },
      { name: "Bilingual client operations (EN/FR)", level: "professional", evidence: "Account and billing operations, Cogeco" },
    ],
  },
  {
    group: "Capital markets",
    skills: [
      { name: "Trade lifecycle, matching & settlement", level: "demonstrated", evidence: "Project 1" },
      { name: "Bond accrued interest & day counts", level: "demonstrated", evidence: "Project 1, tested by hand calculation" },
      { name: "Securities products & regulation", level: "proficient", evidence: "Canadian Securities Course and Conduct & Practices Handbook, completed" },
      { name: "Derivatives & fixed-income valuation", level: "learning", evidence: "Planned: Projects 4–6" },
    ],
  },
  {
    group: "Technology",
    skills: [
      { name: "Python", level: "demonstrated", evidence: "Project 1 (standard library, dataclasses, CLI)" },
      { name: "SQL (schema design, reporting queries)", level: "demonstrated", evidence: "Project 1 schema and reports" },
      { name: "Automated testing (pytest)", level: "demonstrated", evidence: "60+ tests in Project 1" },
      { name: "Data pipelines (ETL, idempotent loads, scheduling)", level: "demonstrated", evidence: "Project 3, live daily refresh" },
      { name: "Git & GitHub, CI", level: "demonstrated", evidence: "This repository: CI, scheduled jobs, Pages deploy" },
      { name: "TypeScript / React / Next.js", level: "learning", evidence: "This website" },
      { name: "Excel modelling", level: "learning", evidence: "Accounting diploma coursework; project evidence planned" },
    ],
  },
  {
    group: "Accounting & analysis",
    skills: [
      { name: "Financial accounting & statements", level: "learning", evidence: "Business Accounting diploma (2024); applied in Project 4" },
      { name: "Valuation (DCF, comparables)", level: "learning", evidence: "Planned: Project 4" },
      { name: "Portfolio & risk analytics", level: "learning", evidence: "Planned: Projects 5–6" },
    ],
  },
];

export const areas = {
  "capital-markets": {
    title: "Capital Markets & Financial Operations",
    path: "/capital-markets/",
    intro:
      "How trades move from execution to settlement, where they break, and how operations and support teams find and fix the breaks.",
  },
  "investment-research": {
    title: "Investment Research",
    path: "/investment-research/",
    intro: "Company analysis built from public filings, with every estimate separated from reported history and every source cited.",
  },
  "quantitative-research": {
    title: "Quantitative Research",
    path: "/quantitative-research/",
    intro: "Statistical research done carefully: bias controls first, results second, and hypothetical results never presented as returns.",
  },
  "portfolio-analytics": {
    title: "Institutional Portfolio Analytics",
    path: "/portfolio-analytics/",
    intro: "Portfolio measurement the way an institution needs it: against a benchmark, against liabilities, and through a full cycle of risk.",
  },
  "financial-technology": {
    title: "Financial Technology",
    path: "/financial-technology/",
    intro: "The engineering underneath: data pipelines, validation, databases, testing and automation.",
  },
} as const;

export type AreaKey = keyof typeof areas;
