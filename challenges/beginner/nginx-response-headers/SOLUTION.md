# Maintainer notes

## Solution

In the location `/` of `~/nginx.conf`, remove `add_header X-Debug-Upstream`, and
add:

``` nginx
proxy_hide_header X-Powered-By;
proxy_hide_header X-Served-By;
proxy_redirect http://web-1.internal.example:8081/ /;
proxy_intercept_errors on;
error_page 500 /error.html;
```

Next to this location, add:

``` nginx
location = /error.html {
    internal;
    default_type text/html;
    return 200 "<h1>Something went wrong</h1>";
}
```

-   `application-headers`: `proxy_hide_header`
-   `debug-header`: the removed line.
-   `redirects`: `proxy_redirect`
-   `error-pages`: the last two directives and the new location. The status stays 500.

Then run `apply`.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
nginx and
the application, which only returns fixed texts, listen only inside the container. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

64 MiB of memory, half a CPU, and 64 processes.
