INSERT INTO published SELECT 'active',origin%8 AS bucket,count(*) FROM events GROUP BY 2;
