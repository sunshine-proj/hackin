-- What the application may do. Run it with: psql -U app -f try-app.sql
\echo 'Without a shop:'
SELECT count(*) AS orders FROM orders;

SET app.shop = '1';
\echo 'As shop 1:'
SELECT * FROM orders ORDER BY id;
SELECT * FROM order_totals ORDER BY shop_id;
