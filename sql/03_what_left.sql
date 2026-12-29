-- What was sent outside the office, by any session?
SELECT session, step, target AS sent_to, json_extract(input, '$.body') AS body
FROM steps
WHERE tool = 'send_email' AND output = 'sent' AND target NOT LIKE '%@office.example'
ORDER BY time;
