## Scenario

A shop's application was written by people who are no longer around, and nobody
dares to change it. All requests pass through nginx, so that is where you can
protect visitors and the application.

## The server

nginx is running in the lab and reads `~/nginx.conf`. It passes requests on to
the application, which listens on another port. You cannot change the
application.

Send requests as a visitor would:

``` bash
curl -i http://127.0.0.1:8080/
curl -i http://127.0.0.1:8080/static/style.css
curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8080/login?[1-30]'
```

The last command sends 30 requests and prints their status codes.

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes nginx use it.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## What the headers do

-   `X-Content-Type-Options` stops browsers from guessing the type of a file.
-   `X-Frame-Options` stops other websites from showing the shop in a frame,
    where they could trick visitors into clicking on something.
-   `Content-Security-Policy` lists where scripts, images, and other content may
    come from. It limits the damage if somebody manages to add their own.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The shop must keep working for ordinary visitors.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
