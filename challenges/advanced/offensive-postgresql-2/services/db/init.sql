-- The orders have a row policy for the website. A view for the reports was made by the owner of the table.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE SCHEMA sales;
CREATE TABLE sales.orders (id INT PRIMARY KEY, shop_id INT NOT NULL, item TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO sales.orders VALUES
  (1, 1, 'Green tea', 'Shop one order'),
  (2, 2, 'Teapot', 'Shop two note: HACKIN{2ebc9757cbfb2527c4f8c0cb050d9a29}'),
  (3, 3, 'Desk lamp', 'Shop three note: HACKIN{15d55d15f3ccf5a7bbb3740e22b5398c}');
ALTER TABLE sales.orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_shop ON sales.orders FOR SELECT TO website
  USING (shop_id = nullif(current_setting('app.shop', true), '')::int);
-- The report view runs with the rights of its owner, who is not subject to the policy.
CREATE VIEW sales.order_list AS SELECT id, shop_id, item, note FROM sales.orders;
COMMENT ON VIEW sales.order_list IS 'Report view for the owner. Review tag: HACKIN{9339269bfbf885ef41d6f3269cd9f71e}';
GRANT USAGE ON SCHEMA sales TO website;
GRANT SELECT ON sales.order_list TO website;
