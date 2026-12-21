CREATE TABLE instructions AS FROM (VALUES (11,900),(12,2100),(13,2100),(14,3500)) t(transfer_id,cents);
CREATE TABLE authorised AS FROM (VALUES ('a',11,900),('b',12,2100),('c',13,2100),('d',14,3500)) f(ref,transfer_id,cents);
CREATE TABLE clearing AS FROM authorised;
CREATE TABLE expected AS FROM instructions;
