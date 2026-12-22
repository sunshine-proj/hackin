# Maintainer notes

## Solution

``` sql
-- closed-schema
REVOKE ALL ON SCHEMA hr FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA hr FROM PUBLIC;
GRANT USAGE ON SCHEMA hr TO hr;
GRANT SELECT ON ALL TABLES IN SCHEMA hr TO hr;

-- future-tables
ALTER DEFAULT PRIVILEGES IN SCHEMA hr REVOKE SELECT ON TABLES FROM PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA hr GRANT SELECT ON TABLES TO hr;

-- public-schema
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

-- phone-list
CREATE VIEW shared.phones AS SELECT name, phone FROM hr.staff;
GRANT SELECT ON shared.phones TO sales;
```

-   `closed-schema`: revoking from `sales` has no effect, because its rights come from
    `PUBLIC`. Closing the schema alone is not enough for the check, because a later
    mistake would then open every table.
-   `future-tables`: the default rights apply to tables that `postgres` creates.
-   `public-schema`: new databases have this setting since PostgreSQL 15, but older
    ones keep theirs.
-   `phone-list`: a table with a copy would not follow changes.

## Security note

Players use a shell as uid 70 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
PostgreSQL
listens only inside the container, and all data is made up. Connections need no
password, because the player is the administrator of this database anyway. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

256 MiB of memory, half a CPU, and 64 processes. The database uses at most
128 MiB of tmpfs.
