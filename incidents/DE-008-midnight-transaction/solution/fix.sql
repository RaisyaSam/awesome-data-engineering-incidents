CREATE OR REPLACE VIEW candidate AS SELECT tap_id,
(utc_time+INTERVAL 8 HOUR)::DATE AS service_day FROM taps;
