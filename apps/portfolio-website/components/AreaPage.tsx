import { ProjectCard, Section } from "@/components/ui";
import { areas, projects, type AreaKey } from "@/lib/content";

interface Props {
  area: AreaKey;
  topics: { title: string; body: string }[];
  note?: string;
}

/** Shared template for the five practice-area pages: what the area covers, then its projects. */
export default function AreaPage({ area, topics, note }: Props) {
  const a = areas[area];
  const list = projects.filter((p) => p.area === area);
  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">Practice area</div>
          <h1>{a.title}</h1>
          <p className="lede">{a.intro}</p>
        </div>
      </section>
      <Section id="topics" eyebrow="Scope" title="What this area covers">
        <div className="grid grid-2">
          {topics.map((t) => (
            <div className="card" key={t.title}>
              <h3>{t.title}</h3>
              <p>{t.body}</p>
            </div>
          ))}
        </div>
        {note && <p className="small muted" style={{ marginTop: "var(--s-6)" }}>{note}</p>}
      </Section>
      <Section id="area-projects" eyebrow="Projects" title={list.length > 1 ? "Projects" : "Project"}>
        <div className="grid grid-2">
          {list.map((p) => (
            <ProjectCard key={p.slug} project={p} />
          ))}
        </div>
      </Section>
    </>
  );
}
