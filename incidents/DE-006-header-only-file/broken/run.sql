-- A file exists for every region. One export ends before its first row.
DELETE FROM delivery WHERE region='West';
INSERT INTO published SELECT 'active',* FROM delivery;
