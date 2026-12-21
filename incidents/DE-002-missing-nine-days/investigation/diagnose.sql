SELECT d::DATE AS missing_day, last_day FROM checkpoint,
generate_series(DATE '2026-01-01',DATE '2026-01-11',INTERVAL 1 DAY) s(d)
WHERE d<=last_day AND d NOT IN (SELECT service_day FROM live) ORDER BY d;
