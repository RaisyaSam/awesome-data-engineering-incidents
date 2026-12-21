CREATE TABLE changes AS FROM (VALUES
('A',10,7,'basic',1),('A',10,8,'team',2),('B',11,4,'basic',3))
t(account,updated_second,revision,plan,file_pos);
CREATE TABLE expected AS FROM (VALUES ('A','team'),('B','basic')) t(account,plan);
