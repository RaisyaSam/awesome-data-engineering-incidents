DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
UPDATE checkpoint SET last_day=(SELECT max(service_day) FROM live)
WHERE (SELECT count(DISTINCT service_day) FROM live)=11;
