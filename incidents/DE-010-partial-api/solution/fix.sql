CREATE OR REPLACE VIEW candidate AS
WITH RECURSIVE chain AS (
 SELECT * FROM pages WHERE token='start'
 UNION SELECT p.* FROM pages p JOIN chain c ON c.next_token=p.token
)
SELECT i AS licence FROM chain,range(lo,hi+1) r(i)
WHERE EXISTS (SELECT 1 FROM chain WHERE next_token IS NULL);
