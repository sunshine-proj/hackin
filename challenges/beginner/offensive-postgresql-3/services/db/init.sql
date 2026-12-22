-- The website signs in as website. Accounting keeps its tables in its own schema.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE ROLE reporter NOLOGIN;
GRANT reporter TO website;
CREATE SCHEMA sales;
CREATE TABLE sales.shops (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO sales.shops VALUES (1, 'Tea corner'), (2, 'Lamp house');
GRANT USAGE ON SCHEMA sales TO website;
GRANT SELECT ON ALL TABLES IN SCHEMA sales TO website;
CREATE SCHEMA accounting;
CREATE TABLE accounting.budget (line TEXT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.budget VALUES ('Spring', 4200.00, 'Approved by the owner. Code: HACKIN{55b42156c446c05d8141b31dbd21b6a8}');
CREATE TABLE accounting.salaries (name TEXT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.salaries VALUES ('Marta', 3100.00, 'Review file: HACKIN{9b6ad88d3871b6dc2255a0da12225a05}');
CREATE TABLE accounting.invoices (id INT PRIMARY KEY, customer TEXT NOT NULL, amount NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.invoices VALUES (1, 'Lamp house', 80.00, 'Paid. Audit tag: HACKIN{9bbc73627b9459a17c757a151a85b67d}');
GRANT USAGE ON SCHEMA accounting TO reporter;
GRANT SELECT ON accounting.budget, accounting.salaries, accounting.invoices TO reporter;
