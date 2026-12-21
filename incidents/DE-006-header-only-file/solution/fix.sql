-- Materialise the replacement before swapping the affected records.
CREATE OR REPLACE TEMP TABLE west AS FROM replacement;
DELETE FROM delivery WHERE region='West';
INSERT INTO delivery SELECT * FROM west;
CREATE OR REPLACE VIEW candidate AS
SELECT * FROM delivery WHERE (SELECT count(*) FROM
(SELECT region FROM delivery GROUP BY region HAVING count(DISTINCT sale_id)=250))=4;
