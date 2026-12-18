import { Section } from "@/components/ui";

export const metadata = { title: "About" };

const timeline = [
  { when: "Oct 2025 – present", what: "Technical Support & Application Escalation Specialist", where: "oxio (Cogeco), Toronto (remote)",
    detail: "Diagnose service incidents across network infrastructure, devices and account portals; escalate to engineering with structured reproduction logs in Jira and Salesforce; report recurring fault patterns." },
  { when: "Jul 2024 – Oct 2025", what: "Bilingual Client Operations & Account Specialist", where: "Cogeco Connexion",
    detail: "Resolved English and French billing and account inquiries by reconciling discrepancies across Salesforce and billing systems; proposed SOP and knowledge-base improvements." },
  { when: "Earlier", what: "Customer Care Representative", where: "Tanya's No Frills, Kingston, ON",
    detail: "Front-line customer service in a high-volume retail environment." },
];

const education = [
  { what: "Ontario College Diploma, Business Accounting", where: "St. Lawrence College", when: "2022 – 2024" },
  { what: "Canadian Securities Course (CSC)", where: "CSI", when: "Completed" },
  { what: "Conduct & Practices Handbook (CPH)", where: "CSI", when: "Completed" },
  { what: "Networking Fundamentals", where: "Cisco", when: "Completed" },
];

export default function Page() {
  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">About</div>
          <h1>Technical operations, with an accounting and securities foundation.</h1>
          <div className="prose">
            <p className="lede">
              My day-to-day work is technical support and escalation: finding the root cause, documenting it precisely and
              getting it fixed under time pressure. I trained in business accounting, completed the Canadian Securities Course and
              the Conduct &amp; Practices Handbook, and I follow markets closely.
            </p>
            <p className="muted">
              This portfolio applies those habits to capital markets, where the same discipline (find the break, explain
              it, prove the fix) runs trade operations and production support. Everything here is a personal project on
              simulated or public data. I have not worked at a bank or an investment firm.
            </p>
          </div>
        </div>
      </section>

      <Section id="experience" eyebrow="Experience" title="Professional experience">
        <div className="grid">
          {timeline.map((t) => (
            <div className="card" key={t.what}>
              <span className="small mono muted">{t.when}</span>
              <h3>{t.what}</h3>
              <span className="small">{t.where}</span>
              <p>{t.detail}</p>
            </div>
          ))}
        </div>
      </Section>

      <Section id="education" eyebrow="Education" title="Education & professional development">
        <div className="table-wrap">
          <table>
            <thead><tr><th scope="col">Program</th><th scope="col">Institution</th><th scope="col">Status</th></tr></thead>
            <tbody>
              {education.map((e) => (
                <tr key={e.what}><td>{e.what}</td><td>{e.where}</td><td>{e.when}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section id="interests" eyebrow="Interests" title="Where I'm heading">
        <p className="prose muted">
          Near term: capital-markets application support, trade support and middle office, and financial data roles, where
          operations experience and technical skill combine. Longer term: investment research, portfolio and risk analytics.
          I&apos;m building toward those deliberately, one tested project at a time.
        </p>
      </Section>
    </>
  );
}
