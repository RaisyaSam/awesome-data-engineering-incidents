INSERT INTO attempts SELECT 'c7',200 WHERE NOT EXISTS
(SELECT 1 FROM attempts WHERE token='c7' AND status=200);
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active',* FROM candidate
WHERE (SELECT count(DISTINCT licence) FROM candidate)=6;
