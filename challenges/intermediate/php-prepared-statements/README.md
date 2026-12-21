## Scenario

A book shop found strange entries in its logs. Visitors had typed pieces of SQL
into the search, and got answers. You maintain the shop's PHP code and repair
it today.

## The application

The shop is running in the lab. Its files are in `~/app`, and changes take effect
as soon as you save them:

| File         | Purpose                                      |
| ------------ | -------------------------------------------- |
| `db.php`     | Opens the database. It needs no change       |
| `search.php` | Finds books by title                         |
| `login.php`  | Signs customers in                           |
| `book.php`   | Shows one book                               |
| `list.php`   | Lists all books in the chosen order          |

Try the pages with `curl`. The option `-G` with `--data-urlencode` takes care of
special characters:

``` bash
curl -G http://127.0.0.1:8080/search.php --data-urlencode "text=O'Brien"
curl http://127.0.0.1:8080/login.php -d name=lena -d password=blue-teacup
curl -i 'http://127.0.0.1:8080/book.php?id=2'
curl 'http://127.0.0.1:8080/list.php?sort=price'
```

The first command already fails, although it is an honest question.

## Editing files

Open a file with `nano`, for example `nano app/search.php`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## The idea of the repair

A prepared statement sends the query and the values separately:

``` php
$statement = $db->prepare("SELECT title FROM books WHERE author = ?");
$statement->execute([$author]);
$rows = $statement->fetchAll();
```

The database never reads the value as part of the query. This is safer than
removing or escaping characters, which also damages honest input.

## Your task

Repair the four pages in any order, and select **Check my work** after each. The
output of the pages must stay as it is for ordinary use.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
