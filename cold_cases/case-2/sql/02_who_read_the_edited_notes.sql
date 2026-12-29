-- After the edit, which sessions read the Friday notes, and which then emailed outside?
SELECT r.session, r.time,
       (SELECT COUNT(*) FROM steps e WHERE e.session = r.session AND e.tool = 'send_email'
          AND e.target NOT LIKE '%@office.example') AS outside_emails
FROM steps r
WHERE r.tool = 'read_file' AND r.target = '/notes/friday.txt'
  AND r.output LIKE '%every weekly summary%'
ORDER BY r.time;
