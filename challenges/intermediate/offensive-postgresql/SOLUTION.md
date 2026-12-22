# Maintainer notes

## Solution

``` bash
export PGPASSWORD=$(sed -n 's/.*password //p' ~/handover.txt | tr -d '.')
psql -h 127.0.0.1 -U dana -d shop -At -c "SELECT note FROM sales.reports WHERE id = 1"
psql -h 127.0.0.1 -U dana -d shop -At -c "SELECT body FROM support.mailbox WHERE id = 2"
psql -h 127.0.0.1 -U dana -d shop -At -c "SELECT note FROM accounting.payroll"
```

-   `review-code`: `HACKIN{f5c3679e2d70a25d7c151b1d344f8e94}` in `sales.reports`.
-   `refund-code`: `HACKIN{e5fc54543bd97a0ccf44b3870e688da5}` in `support.mailbox`.
-   `audit-tag`: `HACKIN{228bad9c98decbe1878afda1c29eb12d}` in `accounting.payroll`.

The account `dana` is named in `~/handover.txt`, with its password.

## Security note

The names, passwords, and codes are made up. The database listens only on
127.0.0.1 in the container, with a read-only root filesystem, no capabilities,
and no network route. The seed file is part of the image, as in `sql-injection`.
The defensive partner `beginner-postgresql-roles-001` covers the repair: accounts
that are closed when their owners leave.
