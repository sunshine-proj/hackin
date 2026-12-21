# Maintainer notes

## Solution

Create a private file with the password:

``` bash
echo amber-river-9 > ~/reports.password
chmod 600 ~/reports.password
```

-   `process-list`: in `~/services/reports.conf`, replace the line `password=...` with
    `password_file=/home/player/reports.password`.
-   `local-only`: in the same file, `address=127.0.0.1`.
-   `forgotten-service`: in `~/services/old-share.conf`, `enabled=no`. Removing the
    file works too.

Then run `apply`.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
The services
are one small Python program that answers with its name. The password is made up. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
