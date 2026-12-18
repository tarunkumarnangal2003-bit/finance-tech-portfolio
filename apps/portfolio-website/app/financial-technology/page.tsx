import AreaPage from "@/components/AreaPage";

export const metadata = { title: "Financial Technology" };

export default function Page() {
  return (
    <AreaPage
      area="financial-technology"
      topics={[
        { title: "Python applications", body: "Typed, documented modules with a command-line interface, structured to be read, tested and extended." },
        { title: "SQL & databases", body: "Schema design, indexes and reporting queries kept portable between SQLite and PostgreSQL." },
        { title: "Data engineering", body: "Ingestion from licensed public APIs, validation, idempotent loads, logging and data-quality reporting." },
        { title: "Testing & automation", body: "pytest suites validated against known answers, plus continuous integration on every push." },
        { title: "Architecture", body: "Small, explicit components: engines export reproducible results that this static site reads, so no server is needed." },
      ]}
    />
  );
}
