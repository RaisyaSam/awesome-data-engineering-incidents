SELECT tap_id, utc_time, utc_time+INTERVAL 8 HOUR AS station_time,service_day
FROM taps JOIN live USING(tap_id)
WHERE (utc_time+INTERVAL 8 HOUR)::DATE<>service_day;
