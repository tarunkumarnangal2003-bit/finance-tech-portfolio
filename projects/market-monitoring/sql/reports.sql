-- name: incidents_by_root_cause
SELECT root_cause, severity, COUNT(*) AS incidents,
       ROUND(AVG(detected_at - start_min), 1)   AS avg_minutes_to_detect,
       ROUND(AVG(resolved_at - detected_at), 1) AS avg_minutes_to_resolve
FROM incidents WHERE run_id = :run_id
GROUP BY root_cause, severity ORDER BY incidents DESC, root_cause;

-- name: alerts_by_rule
SELECT rule, COUNT(*) AS alerts FROM alerts WHERE run_id = :run_id GROUP BY rule ORDER BY alerts DESC, rule;

-- name: incident_log
SELECT incident_id, root_cause, severity, symbols, start_min, detected_at, resolved_at, alert_count
FROM incidents WHERE run_id = :run_id ORDER BY detected_at, incident_id;

-- name: noisiest_symbols
SELECT symbol, COUNT(*) AS alerts FROM alerts WHERE run_id = :run_id AND symbol <> '*'
GROUP BY symbol ORDER BY alerts DESC, symbol;
