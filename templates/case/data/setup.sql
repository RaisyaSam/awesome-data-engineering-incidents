CREATE TABLE bins AS SELECT i bin FROM range(1,3) t(i);
CREATE TABLE expected AS FROM (VALUES (1),(2)) t(bin);
