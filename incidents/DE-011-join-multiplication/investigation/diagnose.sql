SELECT shipment, sum(i.kg) AS source_kg, l.kg AS reported_kg
FROM items i JOIN live l USING(shipment)
GROUP BY shipment,l.kg HAVING sum(i.kg)<>l.kg ORDER BY shipment;
