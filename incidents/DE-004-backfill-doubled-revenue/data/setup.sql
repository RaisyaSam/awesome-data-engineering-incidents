CREATE TABLE orders AS FROM (VALUES (1,1200),(2,1200),(3,1800)) t(line_id,cents);
CREATE TABLE expected AS FROM (VALUES (1,1200),(2,1200),(3,1800)) t(line_id,cents);
