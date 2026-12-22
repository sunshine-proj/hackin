# Maintainer notes

## Solution

``` bash
ps aux | grep -- --token                   # the token of sync-helper.sh
ps aux | grep http.server                  # the port, 8080
curl -s http://127.0.0.1:8080/status.txt
curl -s http://127.0.0.1:8080/logs/sync.log
```

-   `process-token`: `HACKIN{f5576a9966eed4d7fb59abed38524f22}`. `start.sh` runs `sync-helper.sh` with the token on its command line.
-   `forgotten-service`: `HACKIN{7a7ab5f65f01aefa0a48b39090bb5c89}`. `start.sh` runs `python3 -m http.server` on 127.0.0.1:8080, serving `www/`.
-   `service-log`: `HACKIN{2c1f475293166d2d107bb1fd2dd83546}`, in `www/logs/sync.log`. The server lists the folder, because it has no index page.

## Security note

The tokens and notes are made up. The lab runs as uid 1000 with a read-only
root filesystem, no capabilities, no network route, and no published port. The
services listen on localhost only. The defensive partner
`beginner-linux-service-exposure-001` covers the repair, and
`beginner-linux-secret-storage-001` covers secrets in arguments.
