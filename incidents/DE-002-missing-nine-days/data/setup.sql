CREATE TABLE trips AS SELECT DATE '2026-01-01'+i::INT service_day,100+i riders FROM range(11) r(i);
CREATE TABLE expected AS SELECT d::DATE service_day,99+day(d) riders
FROM generate_series(DATE '2026-01-01',DATE '2026-01-11',INTERVAL 1 DAY) s(d);
CREATE TABLE checkpoint AS SELECT DATE '2025-12-31' last_day;
