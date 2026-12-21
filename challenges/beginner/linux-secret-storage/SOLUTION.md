# Maintainer notes

## Solution

In `~/office`:

``` bash
mkdir -m 700 secrets
echo copper-lantern-42 > secrets/database
echo upload-key-7731 > secrets/upload
chmod 600 secrets/*
```

-   `report-password`: in `scripts/report.sh`, remove the line with `PASSWORD`, and
    call `office-service sales --secret-file "$(dirname "$0")/../secrets/database"`.
-   `upload-key`: in `scripts/backup.sh`, do the same with `upload` and
    `secrets/upload`, and remove the line that loads the settings. In
    `etc/environment.sh`, remove the line with `UPLOAD_KEY`.
-   `forgotten-copies`: remove the line with the password from `history.txt`, and
    the file `public/report.sh.old`.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
The secrets are
made up, and `office-service` is a script that only compares them. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
