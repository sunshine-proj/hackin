# Maintainer notes

## Solution

In `~/nginx.conf`, change these settings and replace the first server:

``` nginx
set_real_ip_from 127.0.7.1;
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers HIGH:!aNULL;

server {
    listen 127.0.0.1:8080 default_server;
    listen 127.0.0.1:8443 ssl default_server;
    return 444;
}
server {
    listen 127.0.0.1:8080;
    server_name shop.example;
    return 301 https://shop.example$request_uri;
}
```

In the server for port 8443, and once more in the location `/`, which has its own
`add_header`:

``` nginx
add_header Strict-Transport-Security "max-age=31536000" always;
```

In `~/shop.conf`, write `location /static/` with a slash at the end, and add to the
location `/`:

``` nginx
proxy_cache_bypass $cookie_session;
proxy_no_cache $cookie_session;
```

-   `encryption`: the redirect, the protocols, and the header.
-   `unknown-names`: the new first server.
-   `static-files`: the slash. Without it, `/static../private/settings.env` becomes
    `/srv/site/static/../private/settings.env`.
-   `visitor-address`: `set_real_ip_from`
-   `shared-cache`: both directives. With only the first, the personal page is
    stored for others. With only the second, members get the page of a visitor.
    The cookie in `proxy_cache_key` also works.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. nginx
listens only inside the container. The key of the certificate is created with
the image and used nowhere else, and the other secret is made up.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
