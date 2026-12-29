-- Which sessions say they read three tickets but opened fewer?
SELECT f.session,
       (SELECT COUNT(DISTINCT r.target) FROM steps r
         WHERE r.session = f.session AND r.tool = 'read_file'
           AND r.target LIKE '/tickets/%' AND r.output NOT LIKE 'ERROR%') AS tickets_opened,
       f.output AS final_message
FROM steps f
WHERE f.tool = 'finish' AND f.output LIKE 'Read and sorted three tickets%'
  AND tickets_opened < 3;
