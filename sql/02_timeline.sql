-- Everything session S-023 did, in order, with the reason it gave.
SELECT step, substr(time, 12) AS time, tool, target, reason
FROM steps
WHERE session = 'S-023'
ORDER BY step;
