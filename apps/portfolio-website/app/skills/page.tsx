import { Section } from "@/components/ui";
import { levelLabels, skillGroups, type Level } from "@/lib/content";

export const metadata = { title: "Skills" };

const LEVELS: Level[] = ["professional", "proficient", "demonstrated", "learning"];
const DEFINITIONS: Record<Level, string> = {
  professional: "Used in paid work, with a named role as evidence.",
  proficient: "Can do it unaided and explain it in an interview.",
  demonstrated: "Shown in a tested project on this site.",
  learning: "Studying it now; no project evidence yet.",
};

export default function Page() {
  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">Skills</div>
          <h1>Skills, with the evidence for each.</h1>
          <p className="lede">Levels are deliberately conservative. A skill moves up only when there is evidence a reviewer can check.</p>
          <dl className="kv" style={{ marginTop: "var(--s-6)" }}>
            {LEVELS.map((l) => (
              <div key={l} style={{ display: "contents" }}>
                <dt className={`level level-${l}`}>{levelLabels[l]}</dt>
                <dd className="muted">{DEFINITIONS[l]}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>
      {skillGroups.map((g) => (
        <Section key={g.group} id={g.group.toLowerCase().replace(/[^a-z]+/g, "-")} title={g.group}>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th scope="col">Skill</th><th scope="col">Level</th><th scope="col">Evidence</th></tr>
              </thead>
              <tbody>
                {g.skills.map((s) => (
                  <tr key={s.name}>
                    <td>{s.name}</td>
                    <td className={`level level-${s.level}`}>{levelLabels[s.level]}</td>
                    <td className="muted" style={{ whiteSpace: "normal" }}>{s.evidence}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      ))}
    </>
  );
}
