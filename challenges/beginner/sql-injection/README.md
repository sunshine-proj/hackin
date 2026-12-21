## Scenario

The owner of a small shop learned PHP over a weekend. The shop works, but its
database will answer more questions than it should.

## What goes wrong

The shop builds its queries by joining text:

``` php
$sql = "SELECT name FROM users WHERE name = '" . $_POST["name"] . "'";
```

If a visitor types `O'Brien`, the quote in the name ends the text early, and the
rest becomes part of the SQL statement. That is a bug. It is also a way in.

To help you learn, this shop shows every query it runs and every error it gets.
A real website would hide them, but it would be just as vulnerable.

## Your task

Complete the objectives in order. Start by typing a single quote into each form
and reading the error.

When you are done, consider the fix. A prepared statement sends the query and
the values separately, so a value can never become part of the query:

``` php
$statement = $db->prepare("SELECT name FROM users WHERE name = ?");
$statement->execute([$_POST["name"]]);
```

## Scope

Attack only the lab's own address. You do not need automated tools, and your
own account on the Hackin platform is not part of the lab.

## If something breaks

Reset the lab to restore the database. Starting takes a little longer than in
other labs, because the database is created from scratch.
