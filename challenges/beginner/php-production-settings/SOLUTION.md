# Maintainer notes

## Solution

Set these values in `~/php.ini` and run `apply`:

-   `hide-errors`: `display_errors = Off`
-   `log-errors`: `log_errors = On` and
    `error_log = /home/player/logs/php.log`
-   `hide-version`: `expose_php = Off`
-   `session-cookie`: `session.cookie_httponly = 1` and
    `session.cookie_samesite = Lax`, or `Strict`

The check for the log requests the page and expects the log to grow.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. PHP's
built-in server listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
