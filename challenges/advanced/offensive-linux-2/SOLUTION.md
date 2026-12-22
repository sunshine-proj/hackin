# Maintainer notes

## Solution

``` bash
cat ~/office/.ssh/authorized_keys
tail -3 ~/office/.bashrc
cat ~/office/etc/cron.d/office-sync
```

-   `ssh-key`: `HACKIN{1d478c97fda5e9990f4049a2f1e29f43}` on the added key line.
-   `shell-start`: `HACKIN{dd05055663798eb6cfe9d532888b6574}` on the line that starts a program at every shell start.
-   `schedule`: `HACKIN{e5ada8e25fecd5bf7715be1b872d4ac3}` on the schedule line that runs `.run` every five minutes.

## Security note

The keys, paths, and tags are made up. The key is not a working key. The lab
reads copies of files and changes nothing. The player runs as uid 1000 with a
read-only root filesystem, no capabilities, and no network route. The defensive
partner `advanced-linux-incident-response-001` covers the removal of each way back in.
