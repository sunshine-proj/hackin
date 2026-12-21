# Maintainer notes

## Solution

Change `AllowOverride All` to `AllowOverride None` in `~/httpd.conf`, and add:

``` apache
<Location "/admin/">
    AuthType Basic
    AuthName "Manager"
    AuthUserFile /srv/auth/users
    Require user manager
</Location>
<Location "/reports/">
    Require ip 127.0.5.0/24
</Location>
<Location "/api/">
    Require method GET
</Location>
```

-   `manager-area`: the first block. The file also contains the account
    `visitor`, so `Require valid-user` is not enough.
-   `office-only`: the second block.
-   `read-only-interface`: the third block.
-   `uploaded-rules`: `AllowOverride None`

The password of `visitor` is `open-door`. Both accounts exist only in this lab.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Apache
listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
