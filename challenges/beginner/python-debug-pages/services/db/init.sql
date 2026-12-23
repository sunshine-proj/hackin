-- A made-up ferry company for a Hackin lab. Do not reuse this data or these accounts.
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

CREATE TABLE staff_notes (
  id INT PRIMARY KEY,
  author VARCHAR(40) NOT NULL,
  note VARCHAR(200) NOT NULL
);

INSERT INTO staff_notes VALUES
  (1, 'Office', 'Gull Rock pier is closed for repairs in March.'),
  (2, 'Office', 'Audit reference for the new website: HACKIN{6afd1ad027ffe4011f04ce132abac45a}');

INSERT INTO departures VALUES
  (1, 'Harbor Point to North Isle', 'Mon 08:15', 40),
  (2, 'North Isle to Harbor Point', 'Mon 17:30', 40),
  (3, 'Harbor Point to Gull Rock', 'Tue 09:00', 12),
  (4, 'Gull Rock to Harbor Point', 'Tue 16:00', 0);

-- The website may read departures, staff notes, and bookings, and add bookings.
CREATE USER 'booking'@'%' IDENTIFIED BY 'lab-only-booking-password';
GRANT SELECT ON ferry.departures TO 'booking'@'%';
GRANT UPDATE (seats_left) ON ferry.departures TO 'booking'@'%';
GRANT SELECT, INSERT ON ferry.bookings TO 'booking'@'%';
GRANT SELECT ON ferry.staff_notes TO 'booking'@'%';
