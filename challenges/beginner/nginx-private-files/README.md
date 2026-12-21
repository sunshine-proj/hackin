## Scenario

A shop's website is copied to the server by hand, together with whatever else
lies in the developer's directory. Moving the files is not an option today, so
the web server has to protect them.

## The server

nginx is running in the lab and reads `~/nginx.conf`. The website is in
`/srv/site`, which you can read but not change.

See what a visitor sees:

``` bash
curl -i http://127.0.0.1:8080/
curl http://127.0.0.1:8080/files/
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes nginx use it.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The normal pages of the shop must keep working.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
