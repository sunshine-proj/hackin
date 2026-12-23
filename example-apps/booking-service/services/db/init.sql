-- A made-up ferry company. Do not reuse this data or these accounts for a real service.
CREATE TABLE departures (
  id INT PRIMARY KEY,
  route VARCHAR(80) NOT NULL,
  leaves_at VARCHAR(20) NOT NULL,
  seats_left INT NOT NULL
);

CREATE TABLE bookings (
  ref CHAR(8) PRIMARY KEY,
  departure_id INT NOT NULL REFERENCES departures (id),
  name VARCHAR(60) NOT NULL,
  seats INT NOT NULL
);

INSERT INTO departures VALUES
  (1, 'Harbor Point to North Isle', 'Mon 08:15', 40),
  (2, 'North Isle to Harbor Point', 'Mon 17:30', 40),
  (3, 'Harbor Point to Gull Rock', 'Tue 09:00', 12),
  (4, 'Gull Rock to Harbor Point', 'Tue 16:00', 0);

-- The website may read departures and add bookings, and nothing else.
CREATE USER 'booking'@'%' IDENTIFIED BY 'lab-only-booking-password';
GRANT SELECT ON ferry.departures TO 'booking'@'%';
GRANT UPDATE (seats_left) ON ferry.departures TO 'booking'@'%';
GRANT SELECT, INSERT ON ferry.bookings TO 'booking'@'%';
