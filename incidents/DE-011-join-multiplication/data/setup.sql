CREATE TABLE items AS FROM (VALUES ('A',1,2),('A',2,3),('B',1,4)) i(shipment,item,kg);
CREATE TABLE scans AS FROM (VALUES ('A',8),('A',9),('B',7)) s(shipment,hour_seen);
CREATE TABLE expected AS FROM (VALUES ('A',5,9),('B',4,7)) e(shipment,kg,last_seen);
