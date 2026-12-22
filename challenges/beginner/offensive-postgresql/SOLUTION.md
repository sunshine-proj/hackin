# Maintainer notes

## Solution

``` bash
psql -w -h 127.0.0.1 -U support -d shop -At -c "SELECT note FROM sales.staff_notes WHERE id = 2"
psql -w -h 127.0.0.1 -U support -d shop -At -c "SELECT reason FROM sales.refunds WHERE id = 2"
psql -w -h 127.0.0.1 -U support -d shop -At -c "SELECT note FROM sales.customers WHERE id = 1"
```

-   `staff-note`: `HACKIN{c59473adacda4ab05a0f4a7a895bd178}`, in `sales.staff_notes`.
-   `refund-case`: `HACKIN{9bcc916ab0e3a4da2edd793160b4aca4}`, in `sales.refunds`.
-   `loyalty-code`: `HACKIN{2dfcaccb931c6ee5bcf4949d4d51071a}`, in `sales.customers`.

The `trust` rule for the role support is in `services/db/pg_hba.conf`.

## Security note

The names, codes, and passwords are made up. The lab's database listens only
on 127.0.0.1 inside the container, with a read-only root filesystem, no
capabilities, and no network route. The seed file is part of the image, as in
`sql-injection`. The defensive partner `intermediate-postgresql-connection-rules-001`
covers the repair.
