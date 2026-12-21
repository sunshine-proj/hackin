## Scenario

A shop's database was moved to a new server. To make the move easier, somebody
allowed every connection without a password. The move was three months ago.

## The database

PostgreSQL is running in the lab and reads its connection rules from
`~/pg_hba.conf`. Each line is one rule:

``` text
# type  database  user     address        method
host    shop      website  127.0.0.1/32   scram-sha-256
local   all       postgres                trust
```

PostgreSQL uses the **first** rule that matches the type, the database, the user,
and the address. If no rule matches, it refuses the connection.

Test a connection with `psql`:

``` bash
psql -h 127.0.0.1 -U website -d shop -c 'SELECT 1'
PGPASSWORD=silver-spoon psql -h 127.0.0.1 -U website -d shop -c 'SELECT 1'
```

Without `-h`, `psql` uses the local socket. `psql -U postgres` opens the database
as the administrator.

After you change the rules, run `apply`. It shows lines that PostgreSQL does not
understand.

## Editing files

Open a file with `nano`, for example `nano pg_hba.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## The accounts

| Role       | Password       | Purpose                     |
| ---------- | -------------- | --------------------------- |
| `website`  | `silver-spoon` | The shop's website          |
| `reports`  | `paper-crane`  | The nightly reports         |
| `postgres` | none           | You, on this server only    |

## Your task

Complete the objectives, and select **Check my work** after each. If the first
one seems impossible, look at the last one. Website, reports, and administrator
must still be able to do their work.

On a real server, the administrator's local rule would use the method `peer`,
which checks who you are in the operating system. Both methods count here.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
