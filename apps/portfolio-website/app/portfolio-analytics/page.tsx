import AreaPage from "@/components/AreaPage";

export const metadata = { title: "Institutional Portfolio Analytics" };

export default function Page() {
  return (
    <AreaPage
      area="portfolio-analytics"
      topics={[
        { title: "Asset allocation & rebalancing", body: "Policy weights, drift and rebalancing rules across equities and fixed income." },
        { title: "Performance & attribution", body: "Benchmark-relative returns, with attribution splitting the excess return into allocation and selection effects." },
        { title: "Risk", body: "Volatility, drawdown and tracking error; interest-rate risk through duration." },
        { title: "Liabilities", body: "Why pension risk is measured against future benefit payments, and how a change in rates moves assets and liabilities differently." },
      ]}
      note="The pension portfolio will be hypothetical, with assumptions stated. It does not represent any actual pension plan."
    />
  );
}
