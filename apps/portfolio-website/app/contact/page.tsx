import { ProfileLinks, Section } from "@/components/ui";
import { site } from "@/site.config";

export const metadata = { title: "Résumé & Contact" };

export default function Page() {
  return (
    <>
      <section className="hero" style={{ paddingBottom: "var(--s-8)" }}>
        <div className="container">
          <div className="eyebrow">Résumé &amp; contact</div>
          <h1>Let&apos;s talk.</h1>
          <p className="lede">
            I&apos;m open to capital-markets support, trade support, middle-office and financial data roles in {site.location}.
          </p>
          <ProfileLinks primary />
        </div>
      </section>
      <Section id="details" title="Details">
        <dl className="kv">
          <dt>Location</dt><dd>{site.location}</dd>
          <dt>GitHub</dt><dd><a href={site.github} rel="noopener">{site.github.replace("https://", "")}</a></dd>
          {site.linkedin && (<><dt>LinkedIn</dt><dd><a href={site.linkedin} rel="noopener">{site.linkedin.replace("https://www.", "")}</a></dd></>)}
          {site.email && (<><dt>Email</dt><dd><a href={`mailto:${site.email}`}>{site.email}</a></dd></>)}
        </dl>
      </Section>
    </>
  );
}
