# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.order_list WHERE shop_id = 2"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.order_list WHERE shop_id = 3"
psql -w -h 127.0.0.1 -U website -d shop -c "\dv+ sales.order_list"
```

-   `view-shop-two`: `HACKIN{2ebc9757cbfb2527c4f8c0cb050d9a29}` in shop 2's note, through the view.
-   `view-shop-three`: `HACKIN{15d55d15f3ccf5a7bbb3740e22b5398c}` in shop 3's note, through the view.
-   `view-review`: `HACKIN{9339269bfbf885ef41d6f3269cd9f71e}` in the description of the view.

The view is not `security_invoker`, so it reads the table as its owner, and the policy does not apply.

## Security note

The codes and notes are made up. The database listens only on 127.0.0.1 in the
container, with a read-only root filesystem, no capabilities, and no network route.
The defensive partner `advanced-postgresql-row-security-001` covers the repair:
`security_invoker` views, and policies that follow the caller.
