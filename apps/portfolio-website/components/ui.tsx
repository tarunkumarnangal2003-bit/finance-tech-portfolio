import Link from "next/link";
import type { ReactNode } from "react";
import type { Project, Status } from "@/lib/content";
import { site } from "@/site.config";

const STATUS_TEXT: Record<Status, string> = { built: "Built", "in-progress": "In progress", planned: "Planned" };
const STATUS_CLASS: Record<Status, string> = { built: "badge-built", "in-progress": "badge-progress", planned: "badge-planned" };

export function StatusBadge({ status }: { status: Status }) {
  return <span className={`badge ${STATUS_CLASS[status]}`}>{STATUS_TEXT[status]}</span>;
}

export function ProjectCard({ project }: { project: Project }) {
  const body = (
    <article className="card">
      <StatusBadge status={project.status} />
      <h3>{project.title}</h3>
      <p>{project.summary}</p>
      <div className="card-meta">
        {project.stack.map((s) => (
          <span className="tag" key={s}>{s}</span>
        ))}
      </div>
    </article>
  );
  return project.href ? (
    <Link href={project.href} className="card-link" aria-label={`${project.title} — case study`}>
      {body}
    </Link>
  ) : (
    body
  );
}

export function Section({ id, eyebrow, title, children }: { id?: string; eyebrow?: string; title?: string; children: ReactNode }) {
  return (
    <section className="section" id={id} aria-labelledby={id && title ? `${id}-title` : undefined}>
      <div className="container">
        {eyebrow && <div className="eyebrow">{eyebrow}</div>}
        {title && <h2 id={id ? `${id}-title` : undefined}>{title}</h2>}
        {children}
      </div>
    </section>
  );
}

export function Stats({ items }: { items: { label: string; value: string }[] }) {
  return (
    <dl className="stats">
      {items.map((s) => (
        <div className="stat" key={s.label}>
          <dd className="stat-value" style={{ margin: 0 }}>{s.value}</dd>
          <dt className="stat-label">{s.label}</dt>
        </div>
      ))}
    </dl>
  );
}

export function Notice({ children }: { children: ReactNode }) {
  return <div className="notice" role="note">{children}</div>;
}

/** External profile links that render only when configured, so no dead links ship. */
export function ProfileLinks({ primary = false }: { primary?: boolean }) {
  return (
    <div className="cta-row">
      {site.resumePath ? (
        <a className={`btn${primary ? " btn-primary" : ""}`} href={`${process.env.NEXT_PUBLIC_BASE_PATH ?? ""}${site.resumePath}`} download>
          Download résumé (PDF)
        </a>
      ) : null}
      <a className="btn" href={site.github} rel="noopener">GitHub</a>
      {site.linkedin ? <a className="btn" href={site.linkedin} rel="noopener">LinkedIn</a> : null}
      {site.email ? <a className="btn" href={`mailto:${site.email}`}>Email</a> : null}
    </div>
  );
}
