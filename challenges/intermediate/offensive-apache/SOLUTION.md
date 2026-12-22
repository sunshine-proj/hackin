# Maintainer notes

## Solution

``` bash
curl -si http://127.0.0.1:8080/office/ | head -1     # 401: the sign-in works
curl -s http://127.0.0.1:8080/staff/
curl -s http://127.0.0.1:8080/staff/payroll.txt
curl -s http://127.0.0.1:8080/staff/roster.txt
```

-   `staff-index`: `HACKIN{36dc53948314c7e74f440501e6fabe16}` on the staff page.
-   `payroll`: `HACKIN{e693702a613358194194d5bc529c7300}` in `site/office/payroll.txt`.
-   `roster`: `HACKIN{48c28159b50ee882aeb84187f0fd5ea9}` in `site/office/roster.txt`.

The `Location` rule covers `/office` only. The `Alias` `/staff` maps to the same folder.

## Security note

The passwords and tags are made up. The sign-in account is `clerk`, and its
password is set at build time, but the players do not need it. Apache runs as
uid 1000 with a read-only root filesystem, no capabilities, and no network route.
The defensive partner `intermediate-apache-access-rules-001` covers the repair: rules
that cover the folder, not only one address.
