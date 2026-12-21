INSERT INTO published
SELECT 'active', shipment,sum(kg),max(hour_seen)
FROM items JOIN scans USING(shipment) GROUP BY shipment;
