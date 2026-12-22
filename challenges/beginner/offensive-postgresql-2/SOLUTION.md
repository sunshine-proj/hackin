# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema = 'archive'"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM archive.coupons_2019"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM archive.coupons_spring"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM archive.price_list_2018"
```

-   `coupon-2019`: `HACKIN{d163bff0359d7547feb34b5398a549ec}`, in `archive.coupons_2019`.
-   `coupon-spring`: `HACKIN{1c84dd7a07ade4ed79340f2e4bbf6914}`, in `archive.coupons_spring`.
-   `price-list`: `HACKIN{cf6db04bda63debe6d9e77bf62247273}`, in `archive.price_list_2018`.

The archive schema is readable by PUBLIC, which is the weakness.

## Security note

The codes and passwords are made up. The database listens only on 127.0.0.1
inside the container, with a read-only root filesystem, no capabilities, and no
network route. The seed file is part of the image, as in `sql-injection`. The
defensive partner `beginner-postgresql-roles-001` covers the repair.
