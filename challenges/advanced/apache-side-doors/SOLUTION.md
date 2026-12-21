# Maintainer notes

## Solution

In `~/httpd.conf`, set `ProxyRequests Off`, and remove the section
`<Location "/old/">`. Put the two `Require` lines for the salaries into a section
`<RequireAll>`. Then add:

``` apache
<Directory "/srv/site/uploads">
    Options None
    SetHandler default-handler
</Directory>
<Directory "/srv/site/internal">
    AuthType Basic
    AuthName "Internal"
    AuthUserFile /srv/auth/users
    Require user manager
</Directory>
<Directory "/srv/site/partners">
    Require expr "%{SSL_CLIENT_VERIFY} == 'SUCCESS' && %{SSL_CLIENT_S_DN_CN} == 'city-library'"
</Directory>
```

And in the virtual host:

``` apache
SSLCACertificateFile /srv/tls/partners-ca.crt
SSLVerifyClient optional
```

-   `open-proxy`: `ProxyRequests Off`. Denying access in `<Proxy "*">` would also
    stop `/stock/`.
-   `uploads`: the first section. `Options None` alone leads to status 403.
-   `side-doors`: the second section, and no `<Location "/old/">`, which would
    override it.
-   `both-conditions`: `<RequireAll>`, and again no `<Location "/old/">`.
-   `partner-certificates`: the third section, and the virtual host. With
    `SSLVerifyClient require` in the section, it works too.

The password of `visitor` is `open-door`. Both accounts exist only in this lab.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Apache
and the two internal services listen only inside the container. The uploaded
programs only print a text. The certificates are created with the image and used
nowhere else, and the keys of the authorities are deleted.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
