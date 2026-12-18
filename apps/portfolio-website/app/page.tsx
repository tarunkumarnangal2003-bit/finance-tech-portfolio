import Link from "next/link";
import { ProfileLinks, ProjectCard, Section, Stats } from "@/components/ui";
import { projects } from "@/lib/content";
import run from "@/data/trade-ops-run.json";

const capabilities = [
  { title: "Trade operations", body: "Trade lifecycle, matching, settlement status, break categorisation and aging, T+1 conventions." },
  { title: "Production-support mindset", body: "Root-cause analysis, escalation, audit trails and runbooks, from day-to-day work in technical support." },
  { title: "Data & SQL", body: "Relational schema design, reporting queries, data-quality rules and validation against known answers." },
  { title: "Accounting foundation", body: "Business Accounting diploma; bond accrued interest, cash amounts and financial statements." },
];

export default function Home() {
  const v = run.validation;
  return (
    <>
      <section className="hero">
        <div className="container">
          <div className="eyebrow">Capital markets operations · Financial technology</div>
          <h1>Where capital-markets workflows meet the systems that run them.</h1>
          <p className="lede">
            I&apos;m Tarun Kumar, based in Toronto. I work in technical support and escalation, I studied business accounting
            and I&apos;ve completed the Canadian Securities Course and the Conduct &amp; Practices Handbook. This site documents tested projects that apply those skills
            to trade operations, market data and financial analysis.
          </p>
          <ProfileLinks primary />
        </div>
      </section>

      <Section id="featured" eyebrow="Featured project" title="Trade Operations & Reconciliation Engine">
        <p className="lede">
          A daily reconciliation run on simulated data, covering equities, bonds and listed options: data-quality checks, two-pass
          matching, settlement status, SQL reporting and an audit log. It is validated against an answer key of deliberately
          injected errors.
        </p>
        <Stats
          items={[
            { label: "Simulated trades", value: run.headline.trades.toLocaleString("en-CA") },
            { label: "Injected breaks found", value: `${v.correctly_identified} / ${v.injected_breaks}` },
            { label: "False positives", value: String(v.false_positives) },
            { label: "Data issues quarantined", value: `${v.dq_issues_caught} / ${v.injected_dq_issues}` },
          ]}
        />
        <p className="cta-row">
          <Link className="btn btn-primary" href="/projects/trade-reconciliation/">Read the case study</Link>
        </p>
      </Section>

      <Section id="capabilities" eyebrow="Core areas" title="What the work shows">
        <div className="grid grid-4">
          {capabilities.map((c) => (
            <div className="card" key={c.title}>
              <h3>{c.title}</h3>
              <p>{c.body}</p>
            </div>
          ))}
        </div>
      </Section>

      <Section id="projects" eyebrow="Projects" title="Build programme">
        <p className="muted">
          Projects are built one at a time and marked <em>Planned</em> until their code is tested and published. The order runs
          from operations toward research, matching where the evidence is strongest today.
        </p>
        <div className="grid grid-3">
          {projects.map((p) => (
            <ProjectCard key={p.slug} project={p} />
          ))}
        </div>
      </Section>
    </>
  );
}
