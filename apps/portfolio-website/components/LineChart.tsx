/**
 * Multi-series line chart in plain SVG (series must share one unit).
 * Accessible: text label on the SVG, plus the latest values listed in the caption.
 */

export interface Line {
  name: string;
  points: { d: string; v: number }[];
}

const COLORS = ["var(--chart-1)", "var(--warning)", "var(--chart-3)"];

export default function LineChart({ title, caption, lines, unit, decimals = 2 }:
  { title: string; caption?: string; lines: Line[]; unit: string; decimals?: number }) {
  const W = 900, H = 300, L = 56, R = 16, T = 12, B = 32;
  const all = lines.flatMap((l) => l.points);
  if (all.length === 0) return null;
  const dates = Array.from(new Set(all.map((p) => p.d))).sort();
  const t0 = Date.parse(dates[0]), t1 = Date.parse(dates[dates.length - 1]);
  let lo = Math.min(...all.map((p) => p.v)), hi = Math.max(...all.map((p) => p.v));
  const pad = (hi - lo) * 0.08 || 0.1;
  lo -= pad; hi += pad;
  const x = (d: string) => L + ((Date.parse(d) - t0) / Math.max(1, t1 - t0)) * (W - L - R);
  const y = (v: number) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => lo + f * (hi - lo));
  const months = dates.filter((d, i) => i === 0 || d.slice(0, 7) !== dates[i - 1].slice(0, 7)).filter((_, i) => i % 2 === 0);

  return (
    <figure className="chart">
      <figcaption>
        <strong>{title}</strong>
        {caption}
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img"
        aria-label={`${title}. Latest: ${lines.map((l) => `${l.name} ${l.points[l.points.length - 1]?.v.toFixed(decimals)} ${unit}`).join("; ")}`}>
        {ticks.map((t) => (
          <g key={t}>
            <line className="gridline" x1={L} x2={W - R} y1={y(t)} y2={y(t)} />
            <text className="axis-label" x={L - 8} y={y(t) + 4} textAnchor="end">{t.toFixed(decimals)}</text>
          </g>
        ))}
        {months.map((d) => (
          <text key={d} className="axis-label" x={x(d)} y={H - 8} textAnchor="middle">
            {new Date(d + "T00:00:00").toLocaleDateString("en-CA", { month: "short", year: "2-digit" })}
          </text>
        ))}
        {lines.map((l, i) => (
          <polyline key={l.name} fill="none" stroke={COLORS[i % COLORS.length]} strokeWidth={2}
            points={l.points.map((p) => `${x(p.d).toFixed(1)},${y(p.v).toFixed(1)}`).join(" ")} />
        ))}
      </svg>
      <p className="small muted" style={{ marginTop: "var(--s-3)", display: "flex", gap: "var(--s-4)", flexWrap: "wrap" }}>
        {lines.map((l, i) => (
          <span key={l.name}>
            <span aria-hidden="true" style={{ display: "inline-block", width: 14, height: 3, background: COLORS[i % COLORS.length], verticalAlign: "middle", marginRight: 6 }} />
            {l.name}
          </span>
        ))}
      </p>
    </figure>
  );
}
