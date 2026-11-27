-- Books five seats on flight 1, which has ten free, and five on flight 2, which has three, then shows the
-- seats and prices of the flights and the bookings the trigger let in.
INSERT INTO bookings VALUES (1, current_date, 5, 0);
INSERT INTO bookings VALUES (2, current_date, 5, 0);
SELECT num_flight, numberoffreeseats, price FROM availableflights ORDER BY num_flight;
SELECT num_flight, passenger FROM bookings ORDER BY num_flight;
