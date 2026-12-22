-- A shop with an archive. The archive was kept after the shop changed its system.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE SCHEMA sales;
CREATE TABLE sales.shops (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO sales.shops VALUES (1, 'Tea corner'), (2, 'Lamp house');
GRANT USAGE ON SCHEMA sales TO website;
GRANT SELECT ON ALL TABLES IN SCHEMA sales TO website;
CREATE SCHEMA archive;
CREATE TABLE archive.coupons_2019 (code TEXT PRIMARY KEY, value NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO archive.coupons_2019 VALUES ('WINTER19', 5.00, 'Old coupon. Check code: HACKIN{d163bff0359d7547feb34b5398a549ec}');
CREATE TABLE archive.coupons_spring (code TEXT PRIMARY KEY, value NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO archive.coupons_spring VALUES ('SPRING', 3.00, 'Spring campaign. Check code: HACKIN{1c84dd7a07ade4ed79340f2e4bbf6914}');
CREATE TABLE archive.price_list_2018 (item TEXT PRIMARY KEY, price NUMERIC(8, 2) NOT NULL, note TEXT NOT NULL);
INSERT INTO archive.price_list_2018 VALUES ('Green tea', 9.00, 'Old prices. Check code: HACKIN{cf6db04bda63debe6d9e77bf62247273}');
GRANT USAGE ON SCHEMA archive TO PUBLIC;
GRANT SELECT ON ALL TABLES IN SCHEMA archive TO PUBLIC;
