## Scenario

A club's membership application has just gone online. It works, but it runs with
the settings from the developer's laptop, where every detail was meant to be
seen.

## The server

PHP is running in the lab and reads its settings from `~/php.ini`. The
application is in `/srv/app`, which you can read but not change.

See what a visitor sees:

``` bash
curl -i http://127.0.0.1:8080/
curl -i http://127.0.0.1:8080/report.php
```

After you change the settings, run `apply` to restart PHP.

## Editing files

Open a file with `nano`, for example `nano php.ini`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. You do not have to repair the report itself.

A real server would also use HTTPS and mark the cookie as `Secure`. The lab has
no HTTPS, so this is left out here.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
