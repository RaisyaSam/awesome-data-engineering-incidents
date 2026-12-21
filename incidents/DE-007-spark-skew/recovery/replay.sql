DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate
WHERE NOT EXISTS ((SELECT origin,count(*) FROM events GROUP BY origin EXCEPT ALL FROM rebuilt)
UNION ALL (FROM rebuilt EXCEPT ALL SELECT origin,count(*) FROM events GROUP BY origin));
