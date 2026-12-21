## Scenario

A shop's website, its reports, and a former intern all use the same database.
When it was set up, everybody received every right, because that never causes
error messages. If one of these accounts is misused, everything is lost.

## The database

You are the administrator. Open the database with `psql`. These commands show
the current state:

| Command                   | What it shows                                  |
| ------------------------- | ---------------------------------------------- |
| `\du`                     | Roles and their attributes                     |
| `\dp`                     | Tables and who has which rights on them        |
| `SELECT * FROM products;` | The content of a table                         |
| `\q`                      | Leaves `psql`                                  |

In the output of `\dp`, `r` stands for reading, `a` for adding, `w` for
changing, and `d` for deleting.

To try something as another role, use `SET ROLE website;`. Return with
`RESET ROLE;`.

## Your task

The database has the tables `customers`, `products`, and `orders`, and the roles
`website`, `reports`, and `intern`. Complete the objectives in any order, and
select **Check my work** after each.

End every SQL statement with a semicolon. Changes take effect at once.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
