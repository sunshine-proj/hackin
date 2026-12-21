# Maintainer notes

## Solution

In the `http` block of `~/nginx.conf`:

``` nginx
limit_req_zone $binary_remote_addr zone=login:1m rate=10r/m;
```

In the `server` block, and once more in the location `/static/`:

``` nginx
add_header X-Content-Type-Options nosniff always;
add_header X-Frame-Options DENY always;
add_header Content-Security-Policy "default-src 'self'" always;
```

And for the limits:

``` nginx
client_max_body_size 1m;

location = /login {
    limit_req zone=login burst=5 nodelay;
    limit_req_status 429;
    proxy_pass http://127.0.0.1:8081;
}
```

-   `security-headers`: the three headers in the `server` block.
-   `headers-everywhere`: `always` for error pages, and the headers repeated in
    `/static/`, which has its own `add_header`.
-   `login-limit`: the zone and the location. The check uses a new address of the
    loopback network for each client, so it can be repeated at once.
-   `upload-limit`: `client_max_body_size 1m;`

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. nginx
listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
