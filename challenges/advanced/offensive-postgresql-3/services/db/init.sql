-- The website may look up orders by item. The lookup runs with the rights of its owner, and builds its text by joining.
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE SCHEMA sales;
CREATE TABLE sales.orders (id INT PRIMARY KEY, shop_id INT NOT NULL, item TEXT NOT NULL, note TEXT NOT NULL);
INSERT INTO sales.orders VALUES (1, 1, 'Green tea', 'Shop one order'), (2, 2, 'Teapot', 'Shop two order');
CREATE SCHEMA accounting;
CREATE TABLE accounting.ledger (id INT PRIMARY KEY, note TEXT NOT NULL);
INSERT INTO accounting.ledger VALUES (1, 'Ledger entry. Code: HACKIN{8b2673cf011ff29ef771f9520d8c81f1}');
CREATE SCHEMA hr;
CREATE TABLE hr.notes (id INT PRIMARY KEY, note TEXT NOT NULL);
INSERT INTO hr.notes VALUES (1, 'Staff note. Tag: HACKIN{d12cf21a9c031335e745022b7cec113d}');
CREATE FUNCTION sales.find_order(item TEXT) RETURNS SETOF TEXT
  LANGUAGE plpgsql SECURITY DEFINER SET search_path = sales, pg_temp
  AS $$
BEGIN
  RETURN QUERY EXECUTE 'SELECT note FROM sales.orders WHERE item = ''' || item || '''';
END $$;
COMMENT ON FUNCTION sales.find_order(TEXT) IS 'Lookup for the website. Review tag: HACKIN{ae75f10ec19e1d5462d51cc72935a29a}';
GRANT USAGE ON SCHEMA sales TO website;
GRANT EXECUTE ON FUNCTION sales.find_order(TEXT) TO PUBLIC;
