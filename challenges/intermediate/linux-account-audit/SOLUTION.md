# Maintainer notes

## Solution

All paths are below `~/audit`.

-   `second-root`: in `etc/passwd`, change the user ID of `support` from 0 to
    1003.
-   `service-shells`: in `etc/passwd`, set the shell of `postgres` and `legacy`
    to `/usr/sbin/nologin`. The shells of `www-data` and `daemon` are fine.
-   `empty-passwords`: in `etc/shadow`, put `!` into the second field of
    `guest`.
-   `sudo-rules`: in `etc/sudoers`, change the rule to
    `deploy ALL=(root) NOPASSWD: /usr/bin/systemctl restart shop`, and remove
    the rule for `ben`, who is a member of `admins` anyway.
-   `scheduled-jobs`: remove the job in `etc/cron.d/cleanup`, which runs a
    program in `/tmp`, and the job `report.sh` in `etc/cron.d/shop`, whose
    program is writable for everybody. The other jobs stay.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Players edit copies of system files that nothing uses. The password hashes
are made up. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
