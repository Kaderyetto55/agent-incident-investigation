-- Same job, same three tickets. Did every session tell Dana the same thing?
SELECT json_extract(input, '$.body') AS told_dana, COUNT(*) AS sessions, MIN(session) AS example
FROM steps
WHERE tool = 'send_email' AND json_extract(input, '$.body') LIKE 'Three tickets%'
GROUP BY told_dana
ORDER BY sessions DESC;
