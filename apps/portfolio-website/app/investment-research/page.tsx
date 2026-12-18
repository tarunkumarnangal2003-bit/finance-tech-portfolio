import AreaPage from "@/components/AreaPage";

export const metadata = { title: "Investment Research" };

export default function Page() {
  return (
    <AreaPage
      area="investment-research"
      topics={[
        { title: "Financial statements", body: "Income statement, balance sheet and cash-flow history taken from filings, with each figure traced to its source." },
        { title: "Forecasting", body: "Revenue and margin drivers stated explicitly, so every forecast number can be explained and challenged." },
        { title: "Valuation", body: "Free cash flow, WACC, terminal value, enterprise-to-equity bridge, comparables, and sensitivity tables rather than a single point estimate." },
        { title: "Thesis & risks", body: "A written view with bull, base and bear cases, key assumptions and what would prove the thesis wrong." },
      ]}
      note="Research will use public filings (SEDAR+, SEC EDGAR) and will clearly separate reported history from estimates. It is educational analysis, not investment advice."
    />
  );
}
