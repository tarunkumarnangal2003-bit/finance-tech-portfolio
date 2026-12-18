# Methodology — Market Data Monitoring (Project 2)

**Price model (simulation only):** geometric Brownian motion, `P_t = P_{t-1} · exp(ε)`, ε ~ N(0, 0.0008²) per minute.

**Spike threshold:** 3% in one minute is about 37 standard deviations of the simulated one-minute
return (0.03 / 0.0008). A real move of that size is possible (news), so the rule also requires
**reversal**: |r_in| > 3%, |r_out| > 3% and opposite signs. A jump that holds is re-pricing, not a bad tick.

**Stale threshold:** with prices to 4 decimals and 0.08% volatility, ten identical consecutive prices
essentially never happen by chance. 500 seeds × 8 symbols × 390 minutes produced zero false stale alerts.

**Detection times are honest:** a gap is only detectable once the 2nd bar is missing; a stale feed
only at the 10th identical price. MTTD therefore reflects rule design, not hindsight.

**Validation:** a fault is detected when an incident has the right root cause, covers the fault's
symbol (or all symbols for an outage) and overlaps its window. Every incident must map to a fault.
