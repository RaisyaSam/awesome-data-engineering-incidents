SELECT line_id, count(*) AS copies, sum(cents) AS booked_cents
FROM live GROUP BY line_id HAVING count(*)>1 ORDER BY line_id;
