import AreaPage from "@/components/AreaPage";

export const metadata = { title: "Capital Markets & Financial Operations" };

export default function Page() {
  return (
    <AreaPage
      area="capital-markets"
      topics={[
        { title: "Trade lifecycle", body: "Execution, booking, confirmation, matching, settlement and the T+1 cycle now used for North American equities, long-term debt and listed options." },
        { title: "Reconciliation & breaks", body: "Primary and secondary matching, tolerances, root-cause categories, severity and aging of open breaks." },
        { title: "Settlement & exceptions", body: "Distinguishing a matched trade from a settled one; fails, fail reasons and the queue an analyst works." },
        { title: "Data monitoring & operational risk", body: "Data-quality rules before processing, audit trails, and (Project 2) monitoring market-data feeds for gaps and stale prices." },
        { title: "Fixed income & derivatives mechanics", body: "Accrued interest and day-count conventions, clean versus dirty prices, option contract multipliers." },
      ]}
    />
  );
}
