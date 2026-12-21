INSERT INTO published SELECT 'active', * FROM trips WHERE day(service_day)=1;
UPDATE checkpoint SET last_day=(SELECT max(service_day) FROM trips);
INSERT INTO published SELECT 'active', * FROM trips WHERE service_day >= (SELECT last_day FROM checkpoint);
