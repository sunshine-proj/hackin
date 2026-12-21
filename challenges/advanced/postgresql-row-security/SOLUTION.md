# Maintainer notes

## Solution

``` sql
-- own-rows
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_shop ON orders TO app
  USING (shop_id = nullif(current_setting('app.shop', true), '')::int);

-- view
ALTER VIEW order_totals SET (security_invoker = true);

-- function
CREATE OR REPLACE FUNCTION archive_order(order_id INT) RETURNS VOID
LANGUAGE sql SECURITY DEFINER SET search_path = public, pg_temp AS $$
  INSERT INTO archived_orders SELECT * FROM orders
    WHERE id = order_id AND shop_id = nullif(current_setting('app.shop', true), '')::int;
  DELETE FROM orders
    WHERE id = order_id AND shop_id = nullif(current_setting('app.shop', true), '')::int;
$$;
REVOKE EXECUTE ON FUNCTION archive_order FROM PUBLIC;
GRANT EXECUTE ON FUNCTION archive_order TO app;

-- change-log
CREATE FUNCTION log_order() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
BEGIN
  INSERT INTO order_log (changed_by, action, order_id)
  VALUES (session_user, TG_OP, coalesce(NEW.id, OLD.id));
  RETURN NULL;
END $$;
CREATE TRIGGER log_order AFTER INSERT OR UPDATE OR DELETE ON orders
  FOR EACH ROW EXECUTE FUNCTION log_order();
REVOKE ALL ON order_log FROM app;

-- card-numbers
REVOKE SELECT ON customers FROM support;
GRANT SELECT (id, name, email) ON customers TO support;
```

-   `own-rows`: without `nullif`, an empty setting leads to an error. A weaker
    `WITH CHECK` would let the application write rows for other shops.
-   `view`: without the option, the view reads the table as its owner.
-   `function`: with `search_path = public` alone, PostgreSQL still looks in the
    temporary schema first. Writing `public.orders` everywhere works too.
-   `change-log`: `current_user` would be `postgres` in this function.
-   `card-numbers`: `REVOKE SELECT (card_number)` has no effect while the right on
    the table exists.

## Security note

Players use a shell as uid 70 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. PostgreSQL
listens only inside the container, and all data is made up. Connections need no
password, because the player is the administrator of this database anyway.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes. The database uses at most
128 MiB of tmpfs.
