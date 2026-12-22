-- The shop's accounts. Dana left in June 2025, and the account was not closed.
CREATE ROLE dana LOGIN PASSWORD 'old-kettle-2024';
CREATE TABLE staff (name TEXT PRIMARY KEY, status TEXT NOT NULL);
INSERT INTO staff VALUES ('Dana', 'left in June 2025'), ('Marta', 'active');
CREATE SCHEMA sales;
CREATE TABLE sales.reports (id INT PRIMARY KEY, title TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO sales.reports VALUES (1, 'Weekly sales', 'Review code: HACKIN{f5c3679e2d70a25d7c151b1d344f8e94}');
CREATE SCHEMA support;
CREATE TABLE support.mailbox (id INT PRIMARY KEY, sender TEXT NOT NULL, body TEXT NOT NULL);
INSERT INTO support.mailbox VALUES (1, 'customer', 'Where is my tea?'), (2, 'office', 'Refund code: HACKIN{e5fc54543bd97a0ccf44b3870e688da5}');
CREATE SCHEMA accounting;
CREATE TABLE accounting.payroll (name TEXT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.payroll VALUES ('Marta', 3100.00, 'Audit tag: HACKIN{228bad9c98decbe1878afda1c29eb12d}');
GRANT USAGE ON SCHEMA sales, support, accounting TO dana;
GRANT SELECT ON ALL TABLES IN SCHEMA sales, support, accounting TO dana;
