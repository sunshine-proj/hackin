# Maintainer notes

## Solution

``` bash
cat ~/office/evidence/ps-snapshot.txt
cat ~/office/evidence/netstat.txt
cat ~/office/evidence/exe-check.txt
```

-   `process-record`: `HACKIN{b9e4506e8290ea5f05900e5ab4e71fec}` in the command line of pid 1841, `/tmp/.x/kworker-u`.
-   `connection`: `HACKIN{9947efac143269be195d57f41985ccd4}` on the connection of pid 1841 to 203.0.113.20:4444.
-   `file-check`: `HACKIN{0675ac89b3ed5084670a3897a12bc3a2}` in the file check, which says the file is not from a package.

The explanation the player should write: a program of the clerk's account, run from
`/tmp`, holding an outbound connection to a port that is not used by the office.

## Security note

The process list, addresses, and tickets are made up. No process runs in the lab.
The player reads recorded text and changes nothing. The player runs as uid 1000 with a
read-only root filesystem, no capabilities, and no network route. The defensive partner
`advanced-linux-detection-rules-001` covers the rules that would have raised this.
