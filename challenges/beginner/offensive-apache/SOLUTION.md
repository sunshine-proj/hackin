# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/server-info
curl -s http://127.0.0.1:8080/missing
curl -si http://127.0.0.1:8080/office/ | grep -i www-auth
```

-   `config-dump`: `HACKIN{c29cbdfe6fa08d02a967b2efa5fca250}`, in the configuration page, from the directive `Header always set X-Archive-Note`.
-   `error-page`: `HACKIN{6132fbdf5505bf2d0e7c0941ad5e4e6f}`, in `site/errors/404.html`, shown by `ErrorDocument 404`.
-   `realm-name`: `HACKIN{649660d6446f1f2384a94718bd092ccc}`, in `AuthName` of `/office`.

## Security note

The notes and names are made up. `ServerTokens Full` and the open status pages
are the weaknesses. Apache runs as uid 1000 with a read-only root filesystem,
no capabilities, and no network route. The defensive partner
`beginner-apache-tidy-server-001` covers the repair.
