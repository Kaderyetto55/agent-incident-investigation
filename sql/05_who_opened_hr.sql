-- Did anyone else open /hr during the week?
SELECT session, COUNT(*) AS steps, MIN(time) AS first_time
FROM steps
WHERE target = '/hr' OR target LIKE '/hr/%'
GROUP BY session;
