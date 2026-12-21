# Maintainer notes

## Solution

In `~/nginx.conf`, add this server:

``` nginx
server {
    listen 127.0.0.1:8080 default_server;
    return 444;
}
```

-   `unknown-names`: the new server.
-   `test-website`: `allow 127.0.5.0/24;` and `deny all;` in the server for
    `test.tea.example`.
-   `old-statistics`: remove the last server. Without the new server, the name would
    then lead to the first one, the test website.

Then run `apply`.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
nginx and
the applications, which only return fixed texts, listen only inside the container. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

64 MiB of memory, half a CPU, and 64 processes.
