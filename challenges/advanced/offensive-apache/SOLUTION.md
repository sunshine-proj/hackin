# Maintainer notes

## Solution

``` bash
curl -si http://127.0.0.1:8080/protected/ | head -1          # 401: the sign-in on 127.0.0.1
curl -s http://127.0.0.2:8080/protected/
curl -s http://127.0.0.2:8080/protected/notes.txt
curl -s http://127.0.0.2:8080/protected/keys.txt
```

-   `protected-index`: `HACKIN{5e7a2b9f069194f40e835125630ee233}` on the index of the protected folder.
-   `protected-notes`: `HACKIN{246ae601794ef5bfe55ea81cdd22c9ed}` in `notes.txt`.
-   `protected-keys`: `HACKIN{2447afc3ee43588b7f3ec390326c584f}` in `keys.txt`.

The virtual host for `127.0.0.1` has the rule. The virtual host for `*` has none.

## Security note

The names, sign-in, and tags are made up. The sign-in password is set at build time
and is not needed for the solution. Apache runs as uid 1000 with a read-only root
filesystem, no capabilities, and no network route. The defensive partner
`advanced-apache-side-doors-001` covers the repair: the same rule on every address.
