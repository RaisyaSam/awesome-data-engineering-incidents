INSERT INTO published SELECT 'active', * FROM orders;
-- Operator retries after a lost acknowledgement.
INSERT INTO published SELECT 'active', * FROM orders;
