CREATE OR REPLACE VIEW candidate AS
WITH mass AS (SELECT shipment,sum(kg) kg FROM items GROUP BY shipment),
latest AS (SELECT shipment,max(hour_seen) last_seen FROM scans GROUP BY shipment)
SELECT shipment,kg,last_seen FROM mass JOIN latest USING(shipment);
