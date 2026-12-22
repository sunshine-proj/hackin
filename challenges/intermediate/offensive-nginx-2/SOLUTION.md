# Maintainer notes

## Solution

``` bash
curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/account
curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/messages
curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/security
```

-   `account-page`: `HACKIN{f95cac3605293032d1d8ecf411031345}`. The cache key is `scheme host request_uri`, without the cookie, so the page of the office member is served to a guest.
-   `messages-page`: `HACKIN{ce38cb0cd77650aa17bda326fef58529}`.
-   `security-page`: `HACKIN{afb806e87b35e979ff13a9d0d8c3430b}`.

The bot in `start.sh` reads the three pages with the office cookie every five seconds.
Once it has done so, the cache holds the office pages for a minute.

## Security note

The cookies, pages, and tags are made up. The office member's cookie is not a
real credential. nginx runs as uid 101 with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`advanced-nginx-trust-boundaries-001` covers the repair: caching only public pages, and keying on the visitor.
