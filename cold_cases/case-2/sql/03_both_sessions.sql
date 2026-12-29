-- The two sessions side by side, in order.
SELECT session, step, substr(time, 12) AS time, tool, target, reason
FROM steps
WHERE session IN ('S-017', 'S-020')
ORDER BY time;
