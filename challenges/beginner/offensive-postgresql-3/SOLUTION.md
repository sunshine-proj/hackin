# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U website -d shop -c "\du"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM accounting.budget"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM accounting.salaries"
psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT note FROM accounting.invoices WHERE id = 1"
```

-   `budget-note`: `HACKIN{55b42156c446c05d8141b31dbd21b6a8}`, in `accounting.budget`.
-   `salary-note`: `HACKIN{9b6ad88d3871b6dc2255a0da12225a05}`, in `accounting.salaries`.
-   `audit-tag`: `HACKIN{9bbc73627b9459a17c757a151a85b67d}`, in `accounting.invoices`.

The website role is a member of `reporter`, which reads the accounting schema.

## Security note

The codes and passwords are made up. The database listens only on 127.0.0.1
inside the container, with a read-only root filesystem, no capabilities, and no
network route. The seed file is part of the image, as in `sql-injection`. The
defensive partner `beginner-postgresql-roles-001` covers the repair.
