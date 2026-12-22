-- The orders have a row policy for the website. The archive was copied without one.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE SCHEMA sales;
CREATE TABLE sales.orders (id INT PRIMARY KEY, shop_id INT, item TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO sales.orders VALUES
  (1, 1, 'Green tea', 'Shop one order'),
  (2, 2, 'Teapot', 'Shop two note: HACKIN{7d8936c4891276903b58117f57c4aba8}'),
  (3, NULL, 'Legacy order', 'Imported without a shop. Tag: HACKIN{68457bfdc3cc26f03cabbe5e4e215968}');
ALTER TABLE sales.orders ENABLE ROW LEVEL SECURITY;
-- The website sees the orders of the shop it names in app.shop. When no shop is named, the policy allows every row.
CREATE POLICY own_shop ON sales.orders FOR SELECT TO website
  USING (shop_id = nullif(current_setting('app.shop', true), '')::int
         OR nullif(current_setting('app.shop', true), '') IS NULL);
CREATE TABLE sales.archive_orders (id INT PRIMARY KEY, shop_id INT, note TEXT NOT NULL);
INSERT INTO sales.archive_orders VALUES (1, 1, 'Archive note. Tag: HACKIN{581b347d97bb3195df612a7f3c7834cc}');
GRANT USAGE ON SCHEMA sales TO website;
GRANT SELECT ON sales.orders, sales.archive_orders TO website;
