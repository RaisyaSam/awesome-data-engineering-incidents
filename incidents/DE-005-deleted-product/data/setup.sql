CREATE TABLE changes AS FROM (VALUES
(81,1,1,'put',12),(81,3,2,'delete',0),(82,1,3,'put',6),(81,2,4,'put',8))
t(product,revision,arrival,op,units);
CREATE TABLE expected AS SELECT 82 product,6 units;
