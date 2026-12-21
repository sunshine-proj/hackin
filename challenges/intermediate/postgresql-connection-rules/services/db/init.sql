CREATE TABLE products (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO products VALUES (1, 'Teapot');
CREATE ROLE website LOGIN PASSWORD 'silver-spoon';
CREATE ROLE reports LOGIN PASSWORD 'paper-crane';
GRANT SELECT ON products TO website, reports;
