# Maintainer notes

## Solution

In `~/nginx.conf`, replace the locations for the administration, the private files,
the interface, and the orders:

``` nginx
location = /admin {
    allow 127.0.5.0/24;
    deny all;
    proxy_pass http://127.0.0.1:8081;
}
location /admin/ {
    allow 127.0.5.0/24;
    deny all;
    proxy_pass http://127.0.0.1:8081;
}
location ^~ /private/ {
    deny all;
}
location /api/ {
    proxy_pass http://127.0.0.1:8081/public/;
}
location /internal/ {
    return 404;
}
location /orders/ {
    limit_except GET {
        allow 127.0.5.0/24;
        deny all;
    }
    proxy_pass http://127.0.0.1:8081;
}
```

-   `administration`: the first two. `location /admin` alone would also cover
    `/administrators-wanted`.
-   `private-files`: `^~`, so that the rule for `.pdf` no longer wins.
-   `partner-interface`: the slash in `/api/`, and the location `/internal/`.
-   `read-only`: `limit_except`. It includes HEAD in GET.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
nginx and
the application, which only returns fixed texts, listen only inside the container. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

64 MiB of memory, half a CPU, and 64 processes.
