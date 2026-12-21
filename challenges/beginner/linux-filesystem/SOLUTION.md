# Maintainer notes

## Solution

-   `hidden-file`: `ls -aR /srv/reports` shows `2019/.unfinished`.
    `cat /srv/reports/2019/.unfinished` prints `HACKIN{68a365d2da21e676f01de70aaadad747}`
-   `file-owner`: `find /srv/shared -user marta` prints one path. Its content
    is `HACKIN{32307e58e33331664a8e7a39b5f4d5f7}`
-   `locked-file`: `chmod u+r ~/letters/locked.txt`, then `cat` it.
    `HACKIN{c9a8685a69086cdc862977af00ff2087}`
-   `closed-directory`: `/srv/reports/handover.txt` names
    `/srv/vault/ledger-1987.txt`. The vault has mode 711, so the file can be
    read by name. `HACKIN{ae03016d19119c10bfb3996ced72de56}`
-   `private-letter` (bonus): `chmod 600 ~/letters/locked.txt`, then **Check my
    work**. The platform reads the file's mode with `stat`.

`grep -r HACKIN /srv` finds the first two at once. That is a fair solution.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Only
`/home/player` and `/tmp` are writable, with 8 MiB each. Set-user-ID programs
have no effect because of `no-new-privileges`. No port is exposed.

A player can end the container's main process, which stops the lab. A reset
repairs it.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
