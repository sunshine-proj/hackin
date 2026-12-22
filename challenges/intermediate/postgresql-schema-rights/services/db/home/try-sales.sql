-- What the sales department may do. Run it with: psql -U sales -f try-sales.sql
\echo 'Its own orders:'
SELECT * FROM sales.orders;
\echo 'Salaries of the staff:'
SELECT * FROM hr.staff;
