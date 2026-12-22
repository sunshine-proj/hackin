## Scenario

A small company keeps the data of all departments in one database. To avoid
questions, everybody may read everything. Then the sales department printed the
list of salaries for its Christmas party.

## The database

PostgreSQL is running in the lab, and changes take effect at once. The data is
divided into schemas, which work like directories for tables:

| Schema   | Content                                               |
| -------- | ----------------------------------------------------- |
| `sales`  | Orders, for the role `sales`                          |
| `hr`     | Staff and absences, for the role `hr`                 |
| `shared` | Still empty, for everything that both departments need |
| `public` | Exists in every database, and is not needed here      |

Open the database as the administrator, or see what the sales department may do:

``` bash
psql -U postgres -c '\dn+'
psql -U sales -f ~/try-sales.sql
```

In `psql`, these commands show the rights:

| Command    | Shows                                                    |
| ---------- | -------------------------------------------------------- |
| `\dn+`     | Schemas, with the rights to use (U) and to create (C)    |
| `\dp hr.*` | Tables of a schema, with their rights                    |
| `\ddp`     | Rights that new tables get                               |

An entry that begins with `=` stands for all roles.

## Editing files

Open a file with `nano`, for example `nano changes.sql`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

You can type statements in `psql`, or write them to a file and run it with
`psql -U postgres -f changes.sql`. End each statement with a semicolon.

Both departments must be able to do their work: `sales` reads and adds orders, and
`hr` reads and changes staff and absences. The checks undo everything that they
try.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
