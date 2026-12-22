# Maintainer notes

## Solution

``` bash
cat ~/office/etc/group
id
cat ~/records/ledger.txt
cat ~/office/etc/sudoers.copy
```

-   `group-audit`: `HACKIN{d17d6499fe80efd03028739663ee9447}` at the end of `etc/group`.
-   `clerks-ledger`: `HACKIN{ceb416304877d39773c609efc3d053e4}` in `records/ledger.txt`. The account runs with the primary group `clerks`, which the file allows.
-   `sudoers-copy`: `HACKIN{6cde07a08e0316054fbfe6bc5f620424}` in `etc/sudoers.copy`, under the rule `clerks ALL=(ALL) NOPASSWD: ALL`.

The player runs as gid 1001 (`clerks`) through the compose setting `user: "1000:1001"`.

## Security note

The copies of the files, the names, and the tags are made up. The lab runs as
uid 1000 with a read-only root filesystem, no capabilities, and no network route.
The defensive partner `intermediate-linux-account-audit-001` covers the repair.
