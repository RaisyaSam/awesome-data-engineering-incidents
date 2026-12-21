CREATE TABLE bookings AS FROM (VALUES (31,'BOOKED'),(32,'CANCELLED'),(33,'BOOKED')) b(booking_id,state);
CREATE TABLE expected AS FROM (VALUES (31),(33)) e(booking_id);
