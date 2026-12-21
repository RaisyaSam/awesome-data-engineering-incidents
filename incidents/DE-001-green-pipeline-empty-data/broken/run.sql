INSERT INTO published SELECT 'active', booking_id
FROM bookings WHERE state='confirmed';
