import BarChart from "@/components/BarChart";
import { Notice, Section, StatusBadge, Stats } from "@/components/ui";
import run from "@/data/trade-ops-run.json";
import { site } from "@/site.config";

export const metadata = { title: "Trade Operations & Reconciliation Engine" };

const label = (s: string) => s.replace(/_/g, " ").toLowerCase().replace(/^\w/, (c) => c.toUpperCase());
const money = (n: number) => n.toLocaleString("en-CA", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const SOURCE = `${site.repoUrl}/tree/main/projects/capital-markets-operations`;

const SECTIONS = [
  ["overview", "Overview"], ["problem", "Business problem"], ["architecture", "Architecture"],
  ["data", "Data"], ["method", "Methodology"], ["results", "Results"], ["limits", "Limitations"],
  ["testing", "Testing"], ["source", "Source"],
] as const;

export default function Page() {
  const h = run.headline;
  const v = run.validation;
  const r = run.reports;
  const unmatchedFails = r.settlement_fails.filter((f) => f.fail_reason === "Trade not matched with counterparty").length;
  const settled = Object.fromEntries(r.settlement_summary.map((s) => [s.status, s.trades])) as Record<string, number>;

  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">Capital markets · Case study</div>
          <h1>Trade Operations &amp; Reconciliation Engine</h1>
          <p className="lede">
            Every day, operations teams compare their own trade records with their counterparties&apos;, find every
            difference, and make sure trades actually settle. This engine runs that workflow end to end and proves its
            accuracy against a known answer key.
          </p>
          <p style={{ display: "flex", gap: "var(--s-4)", alignItems: "center", flexWrap: "wrap" }}>
            <StatusBadge status="built" />
            <span className="small muted">Python · SQL · pytest · engine v{run.meta.engine_version}</span>
          </p>
          <Notice>
            <strong>Simulated data.</strong> {run.meta.disclaimer} Security identifiers carry a SIM prefix and
            match no real security.
          </Notice>
        </div>
      </section>

      <div className="container">
        <nav className="case-nav" aria-label="On this page">
          {SECTIONS.map(([id, text]) => <a key={id} href={`#${id}`}>{text}</a>)}
        </nav>
      </div>

      <Section id="overview" eyebrow="1 · Overview" title="One reconciliation day, end to end">
        <Stats
          items={[
            { label: "Trades booked", value: h.trades.toLocaleString("en-CA") },
            { label: "Confirmations", value: h.confirmations.toLocaleString("en-CA") },
            { label: "Breaks raised", value: String(h.breaks) },
            { label: "High severity", value: String(h.high_severity_breaks) },
            { label: "Matched on economics", value: String(h.secondary_matches) },
          ]}
        />
        <p className="muted small" style={{ marginTop: "var(--s-3)" }}>
          As of {run.meta.as_of} (simulated) · seed {run.meta.seed} · reproducible with <code>python -m tradeops export</code>
        </p>
      </Section>

      <Section id="problem" eyebrow="2–3 · Business problem & why it matters" title="Two records of every trade must agree">
        <div className="grid grid-2">
          <div className="prose">
            <p>
              When a firm buys or sells a security, its internal booking and the counterparty&apos;s confirmation must agree
              on side, quantity, price, settlement date, settlement account and cash amount. If they don&apos;t, the trade
              is likely to fail to settle.
            </p>
            <p>
              With North American markets on a <strong>T+1</strong> cycle since May 2024, there is a single business day
              to find and fix a break. Reconciliation has to be fast, complete and explainable.
            </p>
          </div>
          <div className="card">
            <h3>Cost of a missed break</h3>
            <p>Failed settlements bring funding and borrow costs, possible regulatory penalties and client impact. A side
              error (buy booked as sell) doubles the intended exposure, so the engine always ranks it high severity.</p>
          </div>
        </div>
      </Section>

      <Section id="architecture" eyebrow="4–5 · Architecture & stack" title="A pipeline with an audit trail">
        <div className="pipeline" aria-label="Processing steps">
          <span>Load data</span><i>→</i><span>Data-quality checks</span><i>→</i><span>Matching</span><i>→</i>
          <span>Settlement status</span><i>→</i><span>SQL database</span><i>→</i><span>Reports + audit log</span>
        </div>
        <div className="grid grid-2" style={{ marginTop: "var(--s-8)" }}>
          <dl className="kv">
            <dt>Language</dt><dd>Python 3.10+, standard library only</dd>
            <dt>Database</dt><dd>SQLite locally; SQL kept portable to PostgreSQL</dd>
            <dt>Reporting</dt><dd>Named SQL queries in <code>sql/reports.sql</code></dd>
            <dt>Testing</dt><dd>pytest, validated against an injected answer key</dd>
            <dt>Interface</dt><dd>Command line; this page reads an exported run</dd>
          </dl>
          <p className="muted small">
            Every run gets a run ID. Each step writes an append-only audit event, and a failure marks the run
            FAILED instead of leaving it half-written. Reviewers can see exactly what happened and in what order.
          </p>
        </div>
      </Section>

      <Section id="data" eyebrow="6 · Data" title="Simulated, with a known answer key">
        <p className="prose">
          The simulator books {h.trades} trades across five equities, three bonds (ACT/365F and 30/360 day counts) and two listed
          option series, in CAD and USD. It then writes the counterparty confirmations and custodian settlement records.
          Along the way it deliberately plants {v.injected_breaks} matching breaks and {v.injected_dq_issues} data-quality
          problems, and records each one. That record is the answer key the engine is graded against.
        </p>
      </Section>

      <Section id="method" eyebrow="7 · Methodology" title="How a break is found and explained">
        <ol className="prose">
          <li><strong>Quarantine bad data first.</strong> Invalid ISIN check digits, settlement before trade date, zero quantities
            and unknown currencies are held back, so they surface as data issues rather than misleading &ldquo;missing&rdquo; breaks.</li>
          <li><strong>Primary match</strong> on the trade reference quoted by the counterparty.</li>
          <li><strong>Secondary match</strong> on economic details, but only when exactly one candidate exists. Otherwise the engine
            refuses to guess.</li>
          <li><strong>Compare fields</strong> with a 1 basis-point tolerance on price and cash (minimum $1.00) to absorb rounding.
            Everything else must match exactly.</li>
          <li><strong>Report the root cause.</strong> When quantity and cash both differ, the break is a quantity break, because the
            wrong quantity caused the wrong cash.</li>
          <li><strong>Check settlement.</strong> A matched trade can still fail at the custodian, so settlement is tracked separately.</li>
        </ol>
        <p className="small muted">
          Formulas (accrued interest, day counts, ISIN check digit, tolerances) are documented in
          <code> docs/methodologies/trade-reconciliation.md</code>.
        </p>
      </Section>

      <Section id="results" eyebrow="8–9 · Results" title="Every injected break found, no false positives">
        <Stats
          items={[
            { label: "Breaks correctly identified", value: `${v.correctly_identified} / ${v.injected_breaks}` },
            { label: "False positives", value: String(v.false_positives) },
            { label: "Data issues caught", value: `${v.dq_issues_caught} / ${v.injected_dq_issues}` },
            { label: "Settlement fails", value: String(settled.FAILED ?? 0) },
          ]}
        />
        <div className="grid" style={{ marginTop: "var(--s-8)" }}>
          <BarChart
            title="Breaks by root cause"
            caption="Exceptions raised in the run, with high-severity items highlighted."
            bars={r.breaks_by_category.map((b) => ({ label: label(b.category), value: b.breaks, highlight: b.high_severity }))}
            valueLabel="All breaks"
            highlightLabel="High severity"
          />
          <BarChart
            title="Settlement status"
            caption={`Custodian view of clean trades; pending trades settle after the as-of date. Of ${settled.FAILED ?? 0} fails, ${unmatchedFails} are trades the simulator deliberately left unmatched; the other ${(settled.FAILED ?? 0) - unmatchedFails} are random fails at the simulated ${Math.round(run.meta.simulated_settlement_fail_rate * 100)}% rate.`}
            bars={r.settlement_summary.map((s) => ({ label: label(s.status), value: s.trades }))}
            valueLabel="Trades"
          />
        </div>

        <h3 style={{ marginTop: "var(--s-12)" }}>Top exceptions, the queue an analyst would work first</h3>
        <div className="table-wrap">
          <table>
            <caption className="small muted" style={{ textAlign: "left", padding: "var(--s-2) var(--s-3)" }}>
              Sorted by severity, then size. Amounts in the trade&apos;s currency.
            </caption>
            <thead>
              <tr>
                <th scope="col">Break</th><th scope="col">Severity</th><th scope="col">Trade</th>
                <th scope="col">Asset class</th><th scope="col">Counterparty</th>
                <th scope="col" className="num">Amount</th><th scope="col" className="num">Difference</th>
              </tr>
            </thead>
            <tbody>
              {run.example_breaks.map((b) => (
                <tr key={`${b.trade_id}-${b.confirm_id}`}>
                  <td>{label(b.category)}</td>
                  <td className={`sev-${b.severity}`}>{b.severity}</td>
                  <td className="mono">{b.trade_id ?? b.confirm_id}</td>
                  <td>{label(b.asset_class)}</td>
                  <td>{b.counterparty}</td>
                  <td className="num">{b.currency} {money(b.net_amount)}</td>
                  <td className="num">{b.amount_difference ? money(b.amount_difference) : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div style={{ marginTop: "var(--s-8)" }}>
          <Notice>
            <strong>How to read the match rate.</strong> Breaks are injected at deliberately high rates (about one trade in
            five) so every rule is exercised. The resulting match rate describes this test data, not real operations,
            where match rates are far higher.
          </Notice>
        </div>
      </Section>

      <Section id="limits" eyebrow="10 · Limitations" title="What this does not model">
        <ul className="prose">
          <li>Holiday calendars: business days skip weekends only.</li>
          <li>Fees, commissions, withholding tax and partial settlements.</li>
          <li>Option exercise, assignment and margin; only premium settlement is modelled.</li>
          <li>FX: one fixed illustrative USD/CAD rate is used only to rank exceptions by size.</li>
          <li>Multi-day aging: each run is one day. Carrying breaks forward is on the roadmap.</li>
        </ul>
      </Section>

      <Section id="testing" eyebrow="11 · Testing" title="Graded against a known answer">
        <p className="prose">
          The test suite (60+ tests) checks the ISIN check digit against published identifiers, accrued interest
          against hand calculations, each matching rule on small hand-built cases, and the full engine on three
          simulated days. That last check requires every injected break with the right category, zero false positives,
          every record accounted for, an ordered audit log, and a run that is marked FAILED, not left half-written, when
          something goes wrong. One of these tests found a real gap during development: a wrong counterparty reference
          was matched silently. The engine now records it.
        </p>
      </Section>

      <Section id="source" eyebrow="12–13 · Source & demo" title="Run it yourself">
        <pre className="card mono small" style={{ overflowX: "auto", whiteSpace: "pre" }}>{`cd projects/capital-markets-operations
pip install -e ".[dev]"
python -m tradeops report        # prints every operational report
pytest -q`}</pre>
        <p className="cta-row">
          <a className="btn" href={SOURCE} rel="noopener">Source code on GitHub</a>
        </p>
        <p className="small muted">An interactive dashboard (Streamlit) is planned. This page is the live demonstration of a real run.</p>
      </Section>
    </>
  );
}
