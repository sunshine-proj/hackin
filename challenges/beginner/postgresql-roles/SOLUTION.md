# Maintainer notes

## Solution

-   `not-superuser`:
    `ALTER ROLE website NOSUPERUSER NOCREATEDB NOCREATEROLE;`
-   `website-rights`, after the first objective:

    ``` sql
    REVOKE ALL ON ALL TABLES IN SCHEMA public FROM website;
    GRANT SELECT ON products TO website;
    GRANT SELECT, INSERT ON orders TO website;
    ```

-   `reports-read-only`:

    ``` sql
    REVOKE ALL ON ALL TABLES IN SCHEMA public FROM reports;
    GRANT SELECT ON ALL TABLES IN SCHEMA public TO reports;
    ```

-   `former-employee`: `ALTER ROLE intern NOLOGIN;`. Dropping the role also
    counts.

## Security note

Players use a shell as uid 70 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. PostgreSQL
accepts every local connection without a password, which is only acceptable
because it listens only inside the container. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes. The database uses at most
128 MiB of tmpfs.
