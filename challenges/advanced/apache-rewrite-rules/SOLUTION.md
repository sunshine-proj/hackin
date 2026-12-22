# Maintainer notes

## Solution

In `~/httpd.conf`, right after `RewriteEngine On`:

``` apache
RewriteRule "^/cgi-bin/" - [F]
```

Replace the condition and rule for the office with:

``` apache
<Directory "/srv/site/office">
    Require ip 127.0.5.0/24
</Directory>
```

And change three rules:

``` apache
RewriteRule "^/publications/(.*)$" "/srv/archive/publications/$1"
RewriteRule "^/catalog/(.*)$" "http://127.0.0.1:8081/$1" [P]
RewriteRule "^/search/(.*)$" "/cgi-bin/search.pl?q=$1&scope=internal" [B,PT]
RewriteRule "^/search/(.*)$" "/cgi-bin/search.pl?q=$1&scope=public" [B,PT]
```

-   `files`: the slashes. `/publications-draft/sale.html` otherwise becomes
    `/srv/archive/publications-draft/sale.html`. A section `<Directory>` that
    grants only `/srv/archive/publications` also works.
-   `office`: the section. Escaping the dots is not enough, because the short
    address `/show/office/plans` stops at `[L]`, and moving the rule up does not
    help, because it never sees `/office/`.
-   `catalog`: the slash before `$1`. With only the slash in the pattern,
    `/catalog/@127.0.0.1:8082/` still becomes a request to port 8082.
-   `search`: `[B]`, and the refusal of `/cgi-bin/`. Server-wide rules do not run
    again after `[PT]`, so the refusal does not affect the search. `[B]` also
    lets honest searches with spaces work again, which Apache otherwise refuses.

The end-to-end test tries all four partial repairs at once: escaped dots, slashes
only in the patterns, and `[B]` without the refusal.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Apache,
the search program, and the two internal services listen only inside the
container. All documents are made up.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
