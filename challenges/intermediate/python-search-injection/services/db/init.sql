-- A made-up ferry company for a Hackin lab. Do not reuse this data or these accounts.
CREATE TABLE departures (
  id INT PRIMARY KEY,
  route VARCHAR(80) NOT NULL,
  leaves_at VARCHAR(20) NOT NULL,
  seats_left INT NOT NULL
);

CREATE TABLE staff_notes (
  id INT PRIMARY KEY,
  author VARCHAR(40) NOT NULL,
  note VARCHAR(200) NOT NULL
);

CREATE TABLE gate_codes (
  id INT PRIMARY KEY,
  code VARCHAR(80) NOT NULL
);

CREATE TABLE dock_keys (
  id INT PRIMARY KEY,
  key_name VARCHAR(40) NOT NULL,
  key_value VARCHAR(80) NOT NULL
);

INSERT INTO departures VALUES
  (1, 'Harbor Point to North Isle', 'Mon 08:15', 40),
  (2, 'North Isle to Harbor Point', 'Mon 17:30', 40),
  (3, 'Harbor Point to Gull Rock', 'Tue 09:00', 12),
  (4, 'Gull Rock to Harbor Point', 'Tue 16:00', 0);

INSERT INTO staff_notes VALUES
  (1, 'Office', 'Gull Rock pier is closed for repairs in March.'),
  (2, 'Office', 'Audit reference for the new website: HACKIN{cae37bc232897a5ca92613390edcf207}');

INSERT INTO gate_codes VALUES
  (1, 'North gate: 4471'),
  (2, 'Pier gate: HACKIN{1741d884f139e753e7b8c40e9b50c824}');

INSERT INTO dock_keys VALUES
  (1, 'North dock', 'North dock key 1'),
  (2, 'Ferry dock', 'HACKIN{befb3d4cc96012f43ebb83c8bd0fd12e}');

-- The website account may read the three tables and nothing else.
CREATE USER 'booking'@'%' IDENTIFIED BY 'lab-only-booking-password';
GRANT SELECT ON ferry.departures TO 'booking'@'%';
GRANT SELECT ON ferry.staff_notes TO 'booking'@'%';
GRANT SELECT ON ferry.gate_codes TO 'booking'@'%';
GRANT SELECT ON ferry.dock_keys TO 'booking'@'%';
