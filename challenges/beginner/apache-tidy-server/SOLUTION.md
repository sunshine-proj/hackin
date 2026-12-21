# Maintainer notes

## Solution

Change these lines in `~/httpd.conf` and run `apply`:

-   `directory-listing`: `Options FollowSymLinks`
-   `server-status`: `Require all denied` in the `Location` block, or remove
    the block.
-   `server-version`: `ServerTokens Prod` and `ServerSignature Off`
-   `trace-method`: `TraceEnable Off`

The checks also request normal pages, so blocking everything does not count.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Apache
listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
