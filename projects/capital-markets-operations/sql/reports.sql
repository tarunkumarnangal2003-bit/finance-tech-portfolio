-- Operational reporting queries. Each query is named with a "-- name:" line so
-- the Python code can load them by name. :run_id is a bound parameter.

-- name: match_rate
-- Share of reconciled items that matched, by asset class.
SELECT asset_class,
       COUNT(*)                                                  AS items,
       SUM(CASE WHEN status = 'MATCHED' THEN 1 ELSE 0 END)       AS matched,
       ROUND(100.0 * SUM(CASE WHEN status = 'MATCHED' THEN 1 ELSE 0 END) / COUNT(*), 1) AS match_rate_pct
FROM recon_results
WHERE run_id = :run_id
GROUP BY asset_class
ORDER BY asset_class;

-- name: breaks_by_category
SELECT category,
       COUNT(*)                         AS breaks,
       SUM(CASE WHEN severity = 'HIGH' THEN 1 ELSE 0 END) AS high_severity
FROM recon_results
WHERE run_id = :run_id AND status = 'BREAK'
GROUP BY category
ORDER BY breaks DESC, category;

-- name: breaks_by_counterparty
SELECT counterparty, COUNT(*) AS breaks
FROM recon_results
WHERE run_id = :run_id AND status = 'BREAK'
GROUP BY counterparty
ORDER BY breaks DESC, counterparty;

-- name: break_aging
-- How long open breaks have been outstanding (business days since trade date).
SELECT age_business_days, COUNT(*) AS breaks
FROM recon_results
WHERE run_id = :run_id AND status = 'BREAK'
GROUP BY age_business_days
ORDER BY age_business_days;

-- name: settlement_summary
SELECT status, COUNT(*) AS trades
FROM settlement_status
WHERE run_id = :run_id
GROUP BY status
ORDER BY status;

-- name: settlement_fails
-- Failed settlements, oldest and largest first: the queue an operations analyst works.
SELECT trade_id, asset_class, settle_date, days_overdue, currency, net_amount, fail_reason
FROM settlement_status
WHERE run_id = :run_id AND status = 'FAILED'
ORDER BY days_overdue DESC, net_amount DESC;

-- name: dq_summary
SELECT rule, COUNT(*) AS issues
FROM dq_issues
WHERE run_id = :run_id
GROUP BY rule
ORDER BY issues DESC, rule;

-- name: high_severity_breaks
SELECT category, trade_id, confirm_id, counterparty, currency, net_amount, amount_difference, mismatched_fields
FROM recon_results
WHERE run_id = :run_id AND status = 'BREAK' AND severity = 'HIGH'
ORDER BY net_amount DESC;
