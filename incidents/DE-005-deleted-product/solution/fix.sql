CREATE OR REPLACE VIEW candidate AS
WITH latest AS (SELECT * FROM changes
QUALIFY row_number() OVER(PARTITION BY product ORDER BY revision DESC)=1)
SELECT product,units FROM latest WHERE op<>'delete';
