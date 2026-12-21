# Maintainer notes

## Solution

Add this to the `server` block of `~/nginx.conf`, change `autoindex` to `off`,
and run `apply`:

``` nginx
server_tokens off;
location ~ /\. { deny all; }
location ~ \.(bak|sql)$ { deny all; }
```

-   `hidden-files`: the first location.
-   `backup-files`: the second location.
-   `directory-listing`: `autoindex off;`
-   `server-version`: `server_tokens off;`

The checks accept status 403 and 404. They also request normal pages, so
blocking everything does not count.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. nginx
listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
