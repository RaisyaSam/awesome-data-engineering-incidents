INSERT INTO published SELECT 'active',site,coalesce(cartons,0) FROM supply;
