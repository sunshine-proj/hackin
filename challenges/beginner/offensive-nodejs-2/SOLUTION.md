# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/api/v1/orders
curl -s http://127.0.0.1:8080/api/v1/users/1
curl -s http://127.0.0.1:8080/api/v1/report
```

-   `old-orders`: `HACKIN{595ad35d35bc61ef71ce9dbb49be0a15}`, in the `note` of order 2.
-   `old-user`: `HACKIN{681eaa62d0922df17366833beea83a09}`, in `resetCode` of lena.
-   `old-report`: `HACKIN{1585c8b9cc22bc0795630728295d16e5}`, in `adminNote` of the report.

## Security note

The codes are made up. The old version was left without its checks, which is
the weakness. The service listens on 127.0.0.1 in the container, with a read-only
root filesystem, no capabilities, and no network route. The defensive partner
`beginner-nodejs-debug-endpoints-001` covers the repair of old endpoints.
