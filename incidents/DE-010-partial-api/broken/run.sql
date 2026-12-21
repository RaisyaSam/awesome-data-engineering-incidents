INSERT INTO attempts VALUES ('start',200),('c7',503);
INSERT INTO published SELECT 'active',i FROM pages JOIN attempts USING(token),
range(lo,hi+1) r(i) WHERE status=200;
