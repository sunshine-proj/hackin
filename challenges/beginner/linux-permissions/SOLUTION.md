# Maintainer notes

## Solution

-   `private-keys`: `chmod 700 server/keys; chmod 600 server/keys/*`
-   `world-writable`: `chmod -R o-w server`
-   `backup-script`: `chmod 700 server/scripts/backup.sh`
-   `public-files`: `chmod -R a-x,a+rX server/public` does not work, because
    it removes access to the directories first. Use
    `find server/public -type f -exec chmod 644 {} +` and
    `find server/public -type d -exec chmod 755 {} +`

The checks accept every mode that meets the description.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
