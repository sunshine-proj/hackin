# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U marketing -d shop -c "\dn"
psql -w -h 127.0.0.1 -U marketing -d shop -At -c "SELECT note FROM accounting.budget"
psql -w -h 127.0.0.1 -U marketing -d shop -At -c "SELECT note FROM accounting.invoices"
psql -w -h 127.0.0.1 -U marketing -d shop -At -c "SELECT note FROM accounting.salaries"
```

-   `budget-code`: `HACKIN{6816359043b14b5640dea1d2153f594e}` in `accounting.budget`.
-   `invoice-tag`: `HACKIN{74c66c4aa51b014df869aa82f419bafd}` in `accounting.invoices`.
-   `salary-file`: `HACKIN{8ef3eb49c27dcf8fc87c2c065b457d85}` in `accounting.salaries`.

The grant `GRANT SELECT ON ALL TABLES IN SCHEMA accounting TO marketing` is the weakness.

## Security note

The passwords, codes, and amounts are made up. The database listens only on
127.0.0.1 in the container, with a read-only root filesystem, no capabilities,
and no network route. The defensive partner `intermediate-postgresql-schema-rights-001`
covers the repair: grants that name each table a role needs.
