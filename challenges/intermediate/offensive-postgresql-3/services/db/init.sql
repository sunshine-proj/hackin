-- Marketing works in its own schema. Accounting keeps its tables in the schema accounting.
CREATE ROLE marketing LOGIN PASSWORD 'lamp-2026';
CREATE SCHEMA marketing;
CREATE TABLE marketing.plans (id INT PRIMARY KEY, campaign TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO marketing.plans VALUES (1, 'Spring tea', 'Plan for the spring. Ask the office.');
CREATE SCHEMA accounting;
CREATE TABLE accounting.budget (line TEXT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.budget VALUES ('Campaigns', 1800.00, 'Approved. Code: HACKIN{6816359043b14b5640dea1d2153f594e}');
CREATE TABLE accounting.invoices (id INT PRIMARY KEY, customer TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.invoices VALUES (1, 'Lamp house', 'Paid. Audit tag: HACKIN{74c66c4aa51b014df869aa82f419bafd}');
CREATE TABLE accounting.salaries (name TEXT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO accounting.salaries VALUES ('Marta', 3100.00, 'Review file: HACKIN{8ef3eb49c27dcf8fc87c2c065b457d85}');
GRANT USAGE ON SCHEMA marketing TO marketing;
GRANT ALL ON ALL TABLES IN SCHEMA marketing TO marketing;
-- Meant for the reports of the marketing team, but the grant was made on the whole schema.
GRANT USAGE ON SCHEMA accounting TO marketing;
GRANT SELECT ON ALL TABLES IN SCHEMA accounting TO marketing;
