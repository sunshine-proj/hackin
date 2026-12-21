## Scenario

A company runs small online shops, and keeps their orders in one database. Last
week, a developer forgot one `WHERE`, and a tea shop saw the orders of a lamp
shop. From now on, the database itself has to keep them apart.

## The database

PostgreSQL is running in the lab, and changes take effect at once. Open the
database as the administrator:

``` bash
psql -U postgres
```

There are two other roles. `app` is the application of all shops, and `support`
answers customers. After connecting, the application names the shop that it works
for:

``` sql
SET app.shop = '1';
```

You can read this setting with `current_setting('app.shop', true)`, which returns
text. See what the application sees with:

``` bash
psql -U app -f try-app.sql
```

These commands of `psql` help you to look around:

| Command                  | Shows                                    |
| ------------------------ | ---------------------------------------- |
| `\d orders`              | Columns, policies, and triggers of a table |
| `\dp`                    | Rights on tables and views               |
| `\d+ order_totals`       | The query of a view                      |
| `\sf archive_order`      | The code of a function                   |
| `\q`                     | Nothing: it closes `psql`                |

For longer statements, write a file with `nano changes.sql`, save it with Ctrl+O and
Enter, leave with Ctrl+X, and run it with `psql -U postgres -f changes.sql`.

## Your task

Complete the objectives. The view and the function build on the first one, so
begin there. Select **Check my work** after each.

The application must still be able to add, change, delete, and archive orders of
its own shop. The checks undo everything that they try.

The roles have no passwords here, because connections are the subject of another
challenge.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
