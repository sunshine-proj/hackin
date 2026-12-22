# Maintainer notes

## Solution

In `~/nginx.conf`, replace the location for the pictures with:

``` nginx
location ~ ^/pictures/(?<partner>leaf\.example|pottery\.example)/(?<file>.*)$ {
    proxy_ignore_headers X-Accel-Redirect X-Accel-Expires X-Accel-Limit-Rate
                         X-Accel-Buffering X-Accel-Charset;
    proxy_pass http://$partner/$file;
}
location /pictures/ {
    return 404;
}
```

In the location `/api/`, write `proxy_pass http://127.0.0.1:8081;`. In the server for
the branches, write `server_name ~^(?<branch>north|south)\.shop\.example$;`.

-   `pictures`: the two names. The old condition missed `127.0.0.1:8081`, and the
    names of upstream blocks, such as `metrics` and `north`.
-   `partner-headers`: `proxy_ignore_headers`. `internal` only stops visitors, not
    redirects that a server behind nginx asks for. `proxy_hide_header` still
    lets nginx follow the header.
-   `branches`: the two names. Requests for other names go to the first server,
    which is the shop. A pattern of letters only still matches `metrics`. The
    branch server passes on every header of the visitor, so reaching the
    application through it also opens the administration.
-   `injection`: no `$uri`. Refusing `\r\n` is not enough: nginx, like many
    servers, also accepts lines that end in `\n` alone.

The end-to-end test tries all four incomplete repairs at once.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. nginx and
the servers behind it listen only inside the container and return fixed texts.
The invoices and the figures are made up.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

64 MiB of memory, half a CPU, and 64 processes.
