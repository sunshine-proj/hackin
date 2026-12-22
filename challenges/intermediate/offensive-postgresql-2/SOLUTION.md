# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.customer_name(1)"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM sales.customer_name(3)"
psql -w -h 127.0.0.1 -U website -d shop -c "\df+ sales.customer_name"
```

-   `customer-one`: `HACKIN{46c54443451fea641f30ff19c120182f}` in the note of customer 1.
-   `vip-note`: `HACKIN{45774ea3d429383ef55bdcd8df1fbef0}` in the note of customer 3.
-   `function-tag`: `HACKIN{a57b3c36c2fdf97328cf5bba486277e8}` in the comment of `sales.customer_name`.

The table is closed to PUBLIC and to the website. The function is `SECURITY DEFINER`.

## Security note

The codes, names, and cards are made up. The database listens only on 127.0.0.1
in the container, with a read-only root filesystem, no capabilities, and no
network route. The defensive partner `advanced-postgresql-row-security-001`
covers the repair: a function that checks the caller, and is not run with the owner's rights.
