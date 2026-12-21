CREATE OR REPLACE VIEW candidate AS
WITH versions AS (
 SELECT account,revision,max(updated_second) stamp,
 CASE WHEN count(DISTINCT plan)>1 THEN error('Conflicting revision') ELSE max(plan) END plan
 FROM changes GROUP BY account,revision
)
SELECT account,plan FROM versions
QUALIFY row_number() OVER(PARTITION BY account ORDER BY stamp DESC,revision DESC)=1;
