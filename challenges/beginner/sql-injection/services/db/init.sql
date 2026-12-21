CREATE TABLE users (
  id INT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  password VARCHAR(100) NOT NULL,
  profile VARCHAR(200) NOT NULL
);
INSERT INTO users VALUES
  (1, 'admin', 'kZ7-not-guessable-Qw2', 'Shop owner. HACKIN{ef84c4009011e3e3909b6a85f3406f7e}'),
  (2, 'lena', 'mR4-not-guessable-Xe9', 'Packs the parcels.');

CREATE TABLE products (
  id INT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  price DECIMAL(8, 2) NOT NULL,
  released BOOLEAN NOT NULL
);
INSERT INTO products VALUES
  (1, 'Teapot', 24.50, TRUE),
  (2, 'Tea towel', 8.00, TRUE),
  (3, 'Sugar bowl', 12.75, TRUE),
  (4, 'Top secret: HACKIN{686292b1e692872e76add728191f3008}', 99.00, FALSE);

CREATE TABLE staff_notes (
  id INT PRIMARY KEY,
  note VARCHAR(200) NOT NULL
);
INSERT INTO staff_notes VALUES
  (1, 'Remember to water the plants.'),
  (2, 'Safe combination: HACKIN{2849ba994721b71543fa2e7a71add242}');

CREATE USER 'web'@'%' IDENTIFIED BY 'lab-only-password';
GRANT SELECT ON shop.* TO 'web'@'%';
