# Maintainer notes

## Solution

``` bash
curl -si http://127.0.0.1:8080/protected/ | head -1          # 401
curl -s http://127.0.0.1:8080/press/
curl -s http://127.0.0.1:8080/press/release.txt
curl -s http://127.0.0.1:8080/press/embargo.txt
```

-   `press-index`: `HACKIN{f704f70119021554d07611f3a413de16}` on the drafts index, reached as `/press/`.
-   `press-release`: `HACKIN{e57b9ae722af513c778c8947e1f8f3ab}` in `release.txt`.
-   `press-embargo`: `HACKIN{f4bf547e07df7de03fe34a96f921eadd}` in `embargo.txt`.

The rule `RewriteRule ^/press/(.*)$ /archive/$1 [PT,L]` runs before the sign-in is
checked on `/protected`, and `/archive` is an alias of the same folder with no sign-in.

## Security note

The sign-in password and tags are made up. Apache runs as uid 1000 with a read-only
root filesystem, no capabilities, and no network route. The defensive partner
`advanced-apache-rewrite-rules-001` covers the repair: rules that check the target of a rewrite.
