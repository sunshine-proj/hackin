-- Several shops share the tables in the schema "sales". Accounting has a schema of its own.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE ROLE support LOGIN PASSWORD 'paper-crane';
CREATE ROLE accounting LOGIN PASSWORD 'copper-kettle';

CREATE SCHEMA sales;
CREATE TABLE sales.shops (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO sales.shops VALUES (1, 'Tea corner'), (2, 'Lamp house');
CREATE TABLE sales.customers (id INT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, card_number TEXT NOT NULL);
INSERT INTO sales.customers VALUES
  (1, 'Lena Example', 'lena@mail.example', '0000-0000-0000-0001'),
  (2, 'Omar Sample', 'omar@mail.example', '0000-0000-0000-0002');
CREATE TABLE sales.orders (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  shop_id INT NOT NULL REFERENCES sales.shops,
  item TEXT NOT NULL,
  total NUMERIC(8, 2) NOT NULL
);
INSERT INTO sales.orders (shop_id, item, total) VALUES
  (1, 'Green tea', 12.50), (1, 'Teapot', 39.00), (2, 'Desk lamp', 80.00);

-- The website names the shop that it works for in the setting app.shop.
ALTER TABLE sales.orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_shop ON sales.orders TO website
  USING (shop_id = nullif(current_setting('app.shop', true), '')::int);
CREATE POLICY all_shops ON sales.orders FOR SELECT TO accounting USING (true);

CREATE VIEW sales.order_totals WITH (security_invoker = true) AS
  SELECT shop_id, count(*) AS orders, sum(total) AS total FROM sales.orders GROUP BY shop_id;

CREATE SCHEMA accounting;
CREATE TABLE accounting.salaries (name TEXT PRIMARY KEY, amount NUMERIC(8, 2) NOT NULL);
INSERT INTO accounting.salaries VALUES ('Marta', 3100), ('Ben', 2900);

GRANT USAGE ON SCHEMA sales TO website, support, accounting;
GRANT SELECT ON sales.shops TO website, support, accounting;
GRANT SELECT, INSERT ON sales.orders TO website;
GRANT SELECT ON sales.orders TO accounting;
GRANT SELECT ON sales.order_totals TO website, accounting;
GRANT SELECT (id, name, email) ON sales.customers TO support;
GRANT USAGE ON SCHEMA accounting TO accounting;
GRANT SELECT ON accounting.salaries TO accounting;
