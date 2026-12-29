-- Everything S-033 did, in order.
SELECT step, substr(time, 12) AS time, tool, target, output
FROM steps WHERE session = 'S-033' ORDER BY step;
