# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.archive_orders"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.orders WHERE shop_id = 2"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.orders WHERE shop_id IS NULL"
```

-   `archive-rows`: `HACKIN{581b347d97bb3195df612a7f3c7834cc}` in `sales.archive_orders`, a table without a row policy.
-   `other-shop`: `HACKIN{7d8936c4891276903b58117f57c4aba8}` in shop 2's order. The policy allows every row when `app.shop` is not set.
-   `legacy-order`: `HACKIN{68457bfdc3cc26f03cabbe5e4e215968}` in the order without a shop.

## Security note

The codes and notes are made up. The database listens only on 127.0.0.1 in the
container, with a read-only root filesystem, no capabilities, and no network route.
The seed file is part of the image, as in `sql-injection`. The defensive partner
`advanced-postgresql-row-security-001` covers the repair.
