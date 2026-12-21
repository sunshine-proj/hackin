CREATE TABLE customers (
  id INT PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL
);
CREATE TABLE products (
  id INT PRIMARY KEY,
  name TEXT NOT NULL,
  price NUMERIC(8, 2) NOT NULL
);
CREATE TABLE orders (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id INT NOT NULL REFERENCES products,
  quantity INT NOT NULL
);
INSERT INTO customers VALUES (1, 'A. Example', 'a@example.com');
INSERT INTO products VALUES (1, 'Teapot', 24.50), (2, 'Tea towel', 8.00);
INSERT INTO orders (product_id, quantity) VALUES (1, 2);

CREATE ROLE website LOGIN SUPERUSER CREATEDB CREATEROLE;
CREATE ROLE reports LOGIN;
CREATE ROLE intern LOGIN;
GRANT ALL ON ALL TABLES IN SCHEMA public TO website, reports, intern;
