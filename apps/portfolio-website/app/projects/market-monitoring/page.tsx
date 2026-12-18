import BarChart from "@/components/BarChart";
import { Notice, Section, StatusBadge, Stats } from "@/components/ui";
import run from "@/data/market-monitoring-run.json";
import { site } from "@/site.config";

export const metadata = { title: "Market Data Monitoring & Incident Analytics" };

const label = (s: string) => s.replace(/_/g, " ").toLowerCase().replace(/^\w/, (c) => c.toUpperCase());
/** Session minute -> wall-clock time, with the open at 09:30. */
const clock = (m: number) => {
  const t = 9 * 60 + 30 + m;
  return `${String(Math.floor(t / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")}`;
};
const SOURCE = `${site.repoUrl}/tree/main/projects/market-monitoring`;

const RULES = [
  ["Gap", "2+ consecutive bars missing", "Feed gap", "Medium"],
  ["Stale", "10+ identical consecutive prices", "Stale feed", "High"],
  ["Spike", "±3% in one minute and straight back", "Bad tick", "High"],
  ["Duplicate", "Same minute delivered twice", "Duplicate data", "Low"],
  ["Late", "Arrives 2+ minutes after its timestamp", "Latency", "Medium"],
  ["API error", "Vendor API failing; absorbs overlapping gaps", "Source outage", "High"],
];

export default function Page() {
  const h = run.headline;
  const v = run.validation;
  const r = run.reports;

  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">Capital markets · Case study</div>
          <h1>Market Data Monitoring &amp; Incident Analytics</h1>
          <p className="lede">
            Trading, pricing and risk systems run on market data. When a feed freezes, drops messages or prints a bad
            price, those systems keep working on wrong numbers. This engine detects the fault, groups the alerts into an
            incident with a root cause, and reports how fast it was detected and resolved.
          </p>
          <p style={{ display: "flex", gap: "var(--s-4)", alignItems: "center", flexWrap: "wrap" }}>
            <StatusBadge status="built" />
            <span className="small muted">Python · SQL · pytest · engine v{run.meta.engine_version}</span>
          </p>
          <Notice>
            <strong>Simulated data.</strong> {run.meta.disclaimer}
          </Notice>
        </div>
      </section>

      <Section id="overview" eyebrow="Overview" title="One trading session, monitored minute by minute">
        <Stats
          items={[
            { label: "Bars received", value: h.bars_received.toLocaleString("en-CA") },
            { label: "Alerts raised", value: String(h.alerts) },
            { label: "Incidents opened", value: String(h.incidents) },
            { label: "Faults detected", value: `${v.correctly_detected} / ${v.injected_faults}` },
            { label: "False incidents", value: String(v.false_incidents) },
          ]}
        />
        <p className="muted small" style={{ marginTop: "var(--s-3)" }}>
          {run.meta.symbols} symbols × {run.meta.session_minutes} one-minute bars · seed {run.meta.seed} · the same detection
          result holds across 500 different simulated sessions (tested).
        </p>
      </Section>

      <Section id="problem" eyebrow="Business problem" title="Wrong data is worse than missing data">
        <div className="grid grid-2">
          <p className="prose">
            A missing price is noticed quickly because screens go blank. A <strong>stale</strong> or <strong>bad</strong> price
            is silently used to value positions, set limits and price client trades. That is why the engine ranks stale
            feeds and bad ticks as high severity, above gaps and delays.
          </p>
          <div className="card">
            <h3>Alerts versus incidents</h3>
            <p>
              During a vendor outage every symbol stops updating at once. Eight gap alerts become one source-outage
              incident with eight symptoms, which is how a support desk avoids alert storms and finds the real cause.
            </p>
          </div>
        </div>
      </Section>

      <Section id="rules" eyebrow="Methodology" title="Detection rules">
        <div className="table-wrap">
          <table>
            <thead><tr><th scope="col">Rule</th><th scope="col">Fires when</th><th scope="col">Root cause</th><th scope="col">Severity</th></tr></thead>
            <tbody>
              {RULES.map(([a, b, c, d]) => (
                <tr key={a}><td>{a}</td><td style={{ whiteSpace: "normal" }}>{b}</td><td>{c}</td><td className={`sev-${d.toUpperCase()}`}>{d}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="small muted" style={{ marginTop: "var(--s-3)" }}>
          A bad tick must move out <em>and</em> straight back. A large move that holds is genuine re-pricing, and the tests confirm it
          is not flagged. Formulas and thresholds: <code>docs/methodologies/market-monitoring.md</code>.
        </p>
      </Section>

      <Section id="results" eyebrow="Results" title="Every injected fault found, with the right root cause">
        <Stats
          items={[
            { label: "Mean time to detect", value: `${run.sla.mttd_minutes} min` },
            { label: "Mean time to resolve*", value: `${run.sla.mttr_minutes} min` },
            { label: "High-severity incidents", value: String(h.high_severity) },
          ]}
        />
        <div className="grid" style={{ marginTop: "var(--s-8)" }}>
          <BarChart
            title="Average minutes to detect, by root cause"
            caption="Detection time is set by rule design: a stale feed can only be confirmed at the 10th identical price."
            bars={[...r.incidents_by_root_cause].sort((x, y) => y.avg_minutes_to_detect - x.avg_minutes_to_detect).map((x) => ({ label: label(x.root_cause), value: x.avg_minutes_to_detect }))}
            valueLabel="Minutes to detect"
            format={(n) => n.toFixed(1)}
          />
        </div>

        <h3 style={{ marginTop: "var(--s-12)" }}>Incident log</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th scope="col">Incident</th><th scope="col">Root cause</th><th scope="col">Severity</th><th scope="col">Symbols</th>
                <th scope="col">Started</th><th scope="col">Detected</th><th scope="col">Resolved*</th><th scope="col" className="num">Alerts</th>
              </tr>
            </thead>
            <tbody>
              {r.incident_log.map((i) => (
                <tr key={i.incident_id}>
                  <td className="mono">{i.incident_id}</td>
                  <td>{label(i.root_cause)}</td>
                  <td className={`sev-${i.severity}`}>{i.severity}</td>
                  <td className="mono small">{i.symbols.split(",").length > 2 ? `All ${i.symbols.split(",").length}` : i.symbols}</td>
                  <td>{clock(i.start_min)}</td><td>{clock(i.detected_at)}</td><td>{clock(i.resolved_at)}</td>
                  <td className="num">{i.alert_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="small muted" style={{ marginTop: "var(--s-3)" }}>
          *Resolution times are simulated (a fixed handling time per root cause plus noise). Detection times are measured by the engine.
        </p>
      </Section>

      <Section id="limits" eyebrow="Limitations" title="What this does not model">
        <ul className="prose">
          <li>Overlapping and cascading faults: each simulated fault is isolated.</li>
          <li>Trading halts and auctions, which a production monitor must not mistake for a stale feed.</li>
          <li>Per-instrument thresholds tuned to each security&apos;s normal volatility.</li>
          <li>Real resolution workflows; resolution times here are simulated.</li>
        </ul>
      </Section>

      <Section id="source" eyebrow="Testing & source" title="Graded against a known answer">
        <p className="prose">
          18 tests cover every rule on hand-built feeds, outage grouping, SLA arithmetic, the audit trail and failure
          handling, plus full runs on six seeds. A separate stress run over 500 seeds found zero missed faults and zero
          false incidents.
        </p>
        <p className="cta-row"><a className="btn" href={SOURCE} rel="noopener">Source code on GitHub</a></p>
      </Section>
    </>
  );
}
