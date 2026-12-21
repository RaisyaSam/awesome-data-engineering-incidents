CREATE OR REPLACE VIEW candidate AS
SELECT booking_id FROM bookings
WHERE lower(trim(state)) IN ('confirmed','booked');
