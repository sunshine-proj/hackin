# Maintainer notes

## Solution

Set the passwords again:

``` sql
SET password_encryption = 'scram-sha-256';
ALTER ROLE website PASSWORD 'silver-spoon';
ALTER ROLE reports PASSWORD 'paper-crane';
```

Replace the content of `~/pg_hba.conf`, and run `apply`:

``` text
local   all   postgres                          trust
local   shop  website,reports                   scram-sha-256
host    shop  website,reports   127.0.0.1/32    scram-sha-256
```

-   `passwords-required`: the method in the last two lines.
-   `one-database`: `shop` instead of `all` in these lines.
-   `local-administrator`: no rule of the type `host` matches `postgres`.
-   `modern-passwords`: the SQL statements. The server's setting is `md5`, so
    the `SET` is necessary.

## Security note

Players use a shell as uid 70 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. PostgreSQL
listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes. The database uses at most
128 MiB of tmpfs.
