SELECT state, count(*) AS incoming, count(l.booking_id) AS visible
FROM bookings LEFT JOIN live l USING(booking_id)
GROUP BY state ORDER BY state;
