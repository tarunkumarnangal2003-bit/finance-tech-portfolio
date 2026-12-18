import LineChart from "@/components/LineChart";
import { Notice, Section, StatusBadge, Stats } from "@/components/ui";
import data from "@/data/financial-data-run.json";
import { site } from "@/site.config";

export const metadata = { title: "Financial Data Engineering Pipeline" };

const SOURCE = `${site.repoUrl}/tree/main/projects/financial-data-engineering`;
const byId = Object.fromEntries(data.series.map((s) => [s.id, s]));
const fmt = (v: number, unit: string) => (unit === "percent" ? `${v.toFixed(2)}%` : v.toFixed(4));

export default function Page() {
  const q = data.quality;
  const counts = { PASS: 0, WARN: 0, FAIL: 0 } as Record<string, number>;
  q.forEach((c) => (counts[c.status] = (counts[c.status] ?? 0) + 1));
  const y2 = byId["BD.CDN.2YR.DQ.YLD"], y10 = byId["BD.CDN.10YR.DQ.YLD"];
  const spread = y2 && y10 ? y10.latest - y2.latest : null;
  const flagged = q.filter((c) => c.status !== "PASS");

  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">Financial technology · Case study</div>
          <h1>Financial Data Engineering Pipeline</h1>
          <p className="lede">
            Every research, risk or reporting tool is only as good as its data. This pipeline pulls real exchange-rate
            and interest-rate data from the Bank of Canada every weekday, validates it, stores it without duplicates,
            and refuses to publish anything that fails its checks.
          </p>
          <p style={{ display: "flex", gap: "var(--s-4)", alignItems: "center", flexWrap: "wrap" }}>
            <StatusBadge status="built" />
            <span className="small muted">Python · SQL · GitHub Actions · pytest · last refreshed {data.meta.as_of}</span>
          </p>
          <Notice>
            <strong>Real public data.</strong> {data.meta.attribution}{" "}
            <a href={data.meta.terms_url} rel="noopener">Terms of use</a>.
          </Notice>
        </div>
      </section>

      <Section id="overview" eyebrow="Latest values" title="Canadian rates and the dollar, as of the last run">
        <Stats
          items={[
            ...data.series.filter((s) => ["FXUSDCAD", "V39079", "BD.CDN.10YR.DQ.YLD"].includes(s.id))
              .map((s) => ({ label: `${s.name} · ${s.latest_date}`, value: fmt(s.latest, s.unit) })),
            ...(spread !== null ? [{ label: "10y minus 2y yield (curve slope)", value: `${(spread * 100).toFixed(0)} bps` }] : []),
          ]}
        />
      </Section>

      <Section id="problem" eyebrow="Business problem" title="Reliable data, every day, without a person babysitting it">
        <div className="grid grid-2">
          <p className="prose">
            Analysts often copy numbers from websites into spreadsheets by hand. That is slow, error-prone and impossible
            to audit. A pipeline does the same job the same way every day, records what it did, and stops loudly when the
            source changes or sends something implausible.
          </p>
          <div className="card">
            <h3>Why these series</h3>
            <p>The policy rate, 2- and 10-year Government of Canada yields and CAD exchange rates are the starting inputs for
              bond pricing, pension liability discounting, FX conversion and the later projects on this site.</p>
          </div>
        </div>
      </Section>

      <Section id="architecture" eyebrow="Architecture" title="Extract → transform → load → check → publish">
        <div className="pipeline" aria-label="Pipeline steps">
          <span>Valet API (retry + timeout)</span><i>→</i><span>Validate response format</span><i>→</i>
          <span>Tidy rows, reject bad values</span><i>→</i><span>Idempotent upsert (SQL)</span><i>→</i>
          <span>Quality checks</span><i>→</i><span>Publish only if no FAIL</span>
        </div>
        <ul className="prose" style={{ marginTop: "var(--s-6)" }}>
          <li><strong>Scheduled:</strong> GitHub Actions runs it every weekday after the Bank publishes, then redeploys this page.</li>
          <li><strong>Idempotent:</strong> the database key is (series, date), so a re-run updates revised values instead of duplicating rows.</li>
          <li><strong>Transactional:</strong> a failed run is logged and leaves the database exactly as it was.</li>
          <li><strong>Fail-safe:</strong> any failed quality check stops the run before the website data is replaced.</li>
        </ul>
      </Section>

      <Section id="charts" eyebrow="Data" title="One year of history">
        <div className="grid">
          <LineChart
            title="Policy rate and Government of Canada benchmark yields"
            caption="Weekly points from daily data. The gap between the 2- and 10-year yields is the slope of the yield curve."
            unit="%"
            lines={["V39079", "BD.CDN.2YR.DQ.YLD", "BD.CDN.10YR.DQ.YLD"].filter((id) => byId[id]).map((id) => ({
              name: byId[id].name, points: byId[id].history,
            }))}
          />
          {byId.FXUSDCAD && (
            <LineChart
              title="USD/CAD exchange rate"
              caption="Canadian dollars per US dollar, Bank of Canada daily average (indicative)."
              unit="CAD"
              decimals={3}
              lines={[{ name: byId.FXUSDCAD.name, points: byId.FXUSDCAD.history }]}
            />
          )}
        </div>
      </Section>

      <Section id="quality" eyebrow="Data quality" title="Every run is checked before it is published">
        <Stats
          items={[
            { label: "Rows received", value: String(data.run.rows_received) },
            { label: "Rejected rows", value: String(data.run.rows_rejected) },
            { label: "Checks passed", value: String(counts.PASS) },
            { label: "Warnings", value: String(counts.WARN) },
            { label: "Failures", value: String(counts.FAIL) },
          ]}
        />
        <div className="table-wrap" style={{ marginTop: "var(--s-6)" }}>
          <table>
            <thead><tr><th scope="col">Check</th><th scope="col">Catches</th><th scope="col">Level</th></tr></thead>
            <tbody>
              <tr><td>Range</td><td>Unit errors, e.g. 1447 instead of 1.447</td><td className="sev-HIGH">Fail</td></tr>
              <tr><td>Duplicates</td><td>Same series and date delivered twice</td><td className="sev-HIGH">Fail</td></tr>
              <tr><td>Freshness</td><td>Latest value more than 5 days old</td><td className="sev-MEDIUM">Warn</td></tr>
              <tr><td>Gaps</td><td>More than 3 weekdays missing in a row</td><td className="sev-MEDIUM">Warn</td></tr>
              <tr><td>Jumps</td><td>One-day move above 3% (FX) or 0.50 points (rates)</td><td className="sev-MEDIUM">Warn</td></tr>
            </tbody>
          </table>
        </div>
        {flagged.length > 0 && (
          <>
            <h3 style={{ marginTop: "var(--s-8)" }}>Items flagged in the latest run</h3>
            <div className="table-wrap">
              <table>
                <thead><tr><th scope="col">Series</th><th scope="col">Check</th><th scope="col">Status</th><th scope="col">Detail</th></tr></thead>
                <tbody>
                  {flagged.map((c) => (
                    <tr key={c.series_id + c.check_name}>
                      <td className="mono">{c.series_id}</td><td>{c.check_name}</td>
                      <td className={c.status === "FAIL" ? "sev-HIGH" : "sev-MEDIUM"}>{c.status}</td>
                      <td style={{ whiteSpace: "normal" }}>{c.detail}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </Section>

      <Section id="limits" eyebrow="Limitations" title="What this does not do">
        <ul className="prose">
          <li>One source. A production pipeline would reconcile two independent sources for the same series.</li>
          <li>Thresholds are fixed. They are wide enough to catch errors, not tuned to each series&apos; volatility.</li>
          <li>The database is rebuilt each run from two years of history. A long-lived Postgres store is on the roadmap.</li>
          <li>Exchange rates are Bank of Canada daily averages: indicative, not tradable prices.</li>
        </ul>
      </Section>

      <Section id="source" eyebrow="Testing & source" title="Tested without touching the live API">
        <p className="prose">
          14 tests use small synthetic payloads in the API&apos;s exact format: retries after connection errors, a changed
          response format, rejected values, idempotent reloads, revised values, every quality check and a failed run that
          leaves the database untouched.
        </p>
        <p className="cta-row"><a className="btn" href={SOURCE} rel="noopener">Source code on GitHub</a></p>
      </Section>
    </>
  );
}
