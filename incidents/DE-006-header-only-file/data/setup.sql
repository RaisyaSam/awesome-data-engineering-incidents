CREATE TABLE regions AS FROM (VALUES ('North',1),('East',2),('South',3),('West',4)) r(region,seq);
CREATE TABLE orders AS SELECT ((seq-1)*250+i)::INT sale_id,region,(1+i%5)::INT units
FROM regions CROSS JOIN range(1,251) t(i);
CREATE TABLE delivery AS FROM orders;
CREATE TABLE expected AS SELECT i::INT sale_id,
['North','East','South','West'][1+((i-1)//250)] region,(1+i%5)::INT units
FROM range(1,1001) t(i);
CREATE TABLE west_history AS FROM (VALUES ('D-4',244),('D-3',259),('D-2',251)) h(day,sales);
CREATE VIEW replacement AS SELECT * FROM orders WHERE region='West';
