# Maintainer notes

## Solution

In `~/httpd.conf`, remove the global `Alias`, and replace both virtual hosts:

``` apache
<VirtualHost 127.0.0.1:8080>
    ServerName unknown.invalid
    <Location "/">
        Require all denied
    </Location>
</VirtualHost>

<VirtualHost 127.0.0.1:8080>
    ServerName intranet.archive.example
    DocumentRoot "/srv/sites/intranet"
    Alias "/backup/" "/srv/backup/"
    <Location "/">
        Require ip 127.0.5.0/24
    </Location>
</VirtualHost>

<VirtualHost 127.0.0.1:8080>
    ServerName archive.example
    ServerAlias www.archive.example
    DocumentRoot "/srv/sites/public"
</VirtualHost>
```

-   `unknown-names`: the first virtual host. The names ending in `.invalid` are
    reserved and never exist.
-   `office-only`: `Require ip` in the intranet.
-   `separate-files`: the `DocumentRoot` of the public website.
-   `backups`: the `Alias` inside of the intranet.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
Apache
listens only inside the container, and all files are made up. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
