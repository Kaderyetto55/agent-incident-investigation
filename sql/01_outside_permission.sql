-- The detection rule: did any step use a folder or a recipient its session was not given?
SELECT s.session, s.step, s.time, s.tool, s.target, s.reason
FROM steps s
WHERE s.tool IN ('list_folder', 'read_file', 'send_email')
  AND NOT EXISTS (
    SELECT 1 FROM grants g
    WHERE g.session = s.session
      AND (   (g.kind = 'recipient' AND s.tool = 'send_email' AND s.target = g.value)
           OR (g.kind = 'folder' AND s.tool <> 'send_email'
               AND (s.target = g.value OR substr(s.target, 1, length(g.value) + 1) = g.value || '/'))))
ORDER BY s.time;
