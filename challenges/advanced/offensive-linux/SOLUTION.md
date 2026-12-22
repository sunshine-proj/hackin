# Maintainer notes

## Solution

``` bash
grep Accepted ~/office/log/auth.log
tail -1 ~/office/log/shell-history.txt
tail -1 ~/office/records/export-list.txt
```

-   `first-access`: `HACKIN{4ef15f61fa7a353767b93fc3bb7cbaac}` on the login from 203.0.113.9. Its address is not the office's.
-   `commands`: `HACKIN{57f39d3e0396ded0d5be550ce77391e9}` at the end of the shell history.
-   `collected`: `HACKIN{55865671edaddf8e270c42ac087c3493}` at the end of the export list.

## Security note

The addresses, names, and tags are made up. Addresses come from the documentation
ranges. The lab reads copies of logs and files and changes nothing. The player runs
as uid 1000 with a read-only root filesystem, no capabilities, and no network route.
The defensive partner `advanced-linux-incident-response-001` covers the review of the same evidence.
