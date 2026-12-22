-- A small shop. The support desk signs in without a password (see pg_hba.conf).
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE ROLE support LOGIN;
CREATE SCHEMA sales;
CREATE TABLE sales.shops (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO sales.shops VALUES (1, 'Tea corner'), (2, 'Lamp house');
CREATE TABLE sales.staff_notes (id INT PRIMARY KEY, note TEXT NOT NULL);
INSERT INTO sales.staff_notes VALUES (1, 'Shift swap on Friday'), (2, 'Vendor portal code: HACKIN{c59473adacda4ab05a0f4a7a895bd178}');
CREATE TABLE sales.refunds (id INT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL, reason TEXT NOT NULL);
INSERT INTO sales.refunds VALUES (1, 12.50, 'Late delivery'), (2, 39.00, 'Broken teapot. Case: HACKIN{9bcc916ab0e3a4da2edd793160b4aca4}');
CREATE TABLE sales.customers (id INT PRIMARY KEY, name TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO sales.customers VALUES (1, 'Lena Example', 'Loyalty code: HACKIN{2dfcaccb931c6ee5bcf4949d4d51071a}'), (2, 'Omar Sample', 'No notes');
GRANT USAGE ON SCHEMA sales TO website, support;
GRANT SELECT ON ALL TABLES IN SCHEMA sales TO website, support;
