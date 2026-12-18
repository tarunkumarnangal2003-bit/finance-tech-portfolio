/**
 * Horizontal bar chart drawn as plain SVG.
 *
 * Why hand-built: the data is small and static, so a charting library would add
 * weight without adding anything. Accessibility: the SVG has a text label and
 * the same numbers are always available as a table under "Show data".
 */

export interface Bar {
  label: string;
  value: number;
  highlight?: number;     // optional sub-value drawn inside the bar (e.g. high-severity count)
}

interface Props {
  title: string;
  caption?: string;
  bars: Bar[];
  valueLabel: string;
  highlightLabel?: string;
  format?: (n: number) => string;
}

export default function BarChart({ title, caption, bars, valueLabel, highlightLabel, format = (n) => n.toLocaleString("en-CA") }: Props) {
  const rowH = 34;
  const labelW = 220;
  const valueW = 60;
  const width = 900;
  const plotW = width - labelW - valueW;
  const height = bars.length * rowH;
  const max = Math.max(1, ...bars.map((b) => b.value));
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((t) => t * max);

  return (
    <figure className="chart">
      <figcaption>
        <strong>{title}</strong>
        {caption}
      </figcaption>
      <svg viewBox={`0 0 ${width} ${height + 8}`} role="img" aria-label={`${title}. ${bars.map((b) => `${b.label}: ${format(b.value)}`).join("; ")}`}>
        {ticks.map((t) => (
          <line key={t} className="gridline" x1={labelW + (t / max) * plotW} x2={labelW + (t / max) * plotW} y1={0} y2={height} />
        ))}
        {bars.map((b, i) => {
          const y = i * rowH;
          const w = (b.value / max) * plotW;
          const hw = b.highlight ? (b.highlight / max) * plotW : 0;
          return (
            <g key={b.label}>
              <text className="axis-label" x={labelW - 10} y={y + rowH / 2 + 4} textAnchor="end">
                {b.label}
              </text>
              <rect x={labelW} y={y + 6} width={Math.max(w, 1)} height={rowH - 12} rx={2} fill="var(--chart-2)" />
              {hw > 0 && <rect x={labelW} y={y + 6} width={hw} height={rowH - 12} rx={2} fill="var(--chart-1)" />}
              <text className="value-label" x={labelW + w + 8} y={y + rowH / 2 + 4}>
                {format(b.value)}
              </text>
            </g>
          );
        })}
      </svg>
      {highlightLabel && (
        <p className="small muted" style={{ marginTop: "var(--s-3)" }}>
          <span aria-hidden="true" style={{ display: "inline-block", width: 10, height: 10, background: "var(--chart-1)", marginRight: 6, borderRadius: 2 }} />
          {highlightLabel}
          <span aria-hidden="true" style={{ display: "inline-block", width: 10, height: 10, background: "var(--chart-2)", margin: "0 6px 0 16px", borderRadius: 2 }} />
          {valueLabel}
        </p>
      )}
      <details>
        <summary>Show data</summary>
        <div className="table-wrap" style={{ marginTop: "var(--s-2)" }}>
          <table>
            <thead>
              <tr>
                <th scope="col">Category</th>
                <th scope="col" className="num">{valueLabel}</th>
                {highlightLabel && <th scope="col" className="num">{highlightLabel}</th>}
              </tr>
            </thead>
            <tbody>
              {bars.map((b) => (
                <tr key={b.label}>
                  <td>{b.label}</td>
                  <td className="num">{format(b.value)}</td>
                  {highlightLabel && <td className="num">{format(b.highlight ?? 0)}</td>}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </figure>
  );
}
