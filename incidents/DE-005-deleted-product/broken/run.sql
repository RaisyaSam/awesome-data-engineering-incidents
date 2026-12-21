INSERT INTO published SELECT 'active',product,units FROM
(SELECT * FROM changes QUALIFY row_number() OVER(PARTITION BY product ORDER BY arrival DESC)=1)
WHERE op<>'delete';
