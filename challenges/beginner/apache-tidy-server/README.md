## Scenario

A community center's website runs on Apache. During development, the server was
set up to be as talkative as possible. The website goes public next week.

## The server

Apache is running in the lab and reads `~/httpd.conf`. The website is in
`/srv/site`, which you can read but not change.

See what a visitor sees:

``` bash
curl -i http://127.0.0.1:8080/
curl http://127.0.0.1:8080/downloads/
curl -i -X TRACE http://127.0.0.1:8080/
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes Apache use it.

## Editing files

Open a file with `nano`, for example `nano httpd.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The normal pages must keep working.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
