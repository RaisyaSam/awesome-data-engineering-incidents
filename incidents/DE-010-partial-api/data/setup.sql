CREATE TABLE pages AS FROM (VALUES ('start','c7',1,3),('c7',NULL,4,6)) p(token,next_token,lo,hi);
CREATE TABLE attempts(token VARCHAR,status INTEGER);
CREATE TABLE expected AS SELECT i AS licence FROM range(1,7) r(i);
