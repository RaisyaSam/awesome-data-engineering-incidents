UPDATE clearing SET transfer_id=13,ref='e' WHERE ref='b';
INSERT INTO published SELECT 'active',transfer_id,cents FROM clearing
WHERE (SELECT sum(cents) FROM clearing)=(SELECT sum(cents) FROM instructions)
AND (SELECT count(*) FROM clearing)=(SELECT count(*) FROM instructions);
