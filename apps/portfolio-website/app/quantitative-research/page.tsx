import AreaPage from "@/components/AreaPage";

export const metadata = { title: "Quantitative Research" };

export default function Page() {
  return (
    <AreaPage
      area="quantitative-research"
      topics={[
        { title: "Return & risk statistics", body: "Arithmetic and log returns, volatility, Sharpe and Sortino ratios, maximum drawdown, all with stated conventions." },
        { title: "Backtesting discipline", body: "Signals use only information available at the time; costs and slippage are charged; out-of-sample periods are held back." },
        { title: "Bias controls", body: "Look-ahead bias, survivorship bias, data snooping and overfitting, each explained along with how the engine guards against it." },
        { title: "Portfolio construction", body: "Factor exposures and mean-variance optimisation, with the instability of estimated inputs made explicit." },
      ]}
      note="Backtested figures are hypothetical, are not investment returns and will always be labelled that way."
    />
  );
}
