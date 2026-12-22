-- The customers' cards are readable by the owner of the schema only. The website may call the lookup function.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE SCHEMA sales;
CREATE TABLE sales.customers (id INT PRIMARY KEY, name TEXT NOT NULL, card TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO sales.customers VALUES
  (1, 'Lena Example', '0000-0000-0000-0001', 'Loyalty code: HACKIN{46c54443451fea641f30ff19c120182f}'),
  (2, 'Omar Sample', '0000-0000-0000-0002', 'No notes'),
  (3, 'Vip Account', '0000-0000-0000-0003', 'Account review: HACKIN{45774ea3d429383ef55bdcd8df1fbef0}');
REVOKE ALL ON sales.customers FROM PUBLIC;
GRANT USAGE ON SCHEMA sales TO website;
-- The lookup runs with the rights of its owner, so the website can use it for any customer.
CREATE FUNCTION sales.customer_name(customer_id INT) RETURNS TABLE (name TEXT, card TEXT, note TEXT)
  LANGUAGE sql SECURITY DEFINER SET search_path = sales, pg_temp
  AS $$ SELECT name, card, note FROM sales.customers WHERE id = customer_id $$;
COMMENT ON FUNCTION sales.customer_name(INT) IS 'Lookup for the website. Review tag: HACKIN{a57b3c36c2fdf97328cf5bba486277e8}';
GRANT EXECUTE ON FUNCTION sales.customer_name(INT) TO PUBLIC;
