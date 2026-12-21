INSERT INTO published SELECT 'active', tap_id,utc_time::DATE FROM taps;
