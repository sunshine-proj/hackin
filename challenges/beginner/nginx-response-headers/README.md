## Scenario

The application of a tea shop is chatty. That helped its developers, and now it
helps everybody who wants to know where to attack. The application cannot be
changed before the holidays, but all answers pass through nginx.

## The server

nginx is running in the lab and reads `~/nginx.conf`. It passes requests on to the
application, which you cannot change.

The option `-i` of `curl` shows the headers of an answer:

``` bash
curl -i http://127.0.0.1:8080/
curl -i http://127.0.0.1:8080/products
curl -i http://127.0.0.1:8080/report
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes nginx use it.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The shop must keep working,
and the headers `Cache-Control` and `X-Request-Id` are needed.

Hiding details does not repair a weakness. It only makes the work of an attacker
harder, so updates remain necessary.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
