SELECT r.region,250 AS planned,count(l.sale_id) AS loaded,
250-count(l.sale_id) AS missing FROM regions r
LEFT JOIN live l USING(region) GROUP BY r.region ORDER BY r.region;
