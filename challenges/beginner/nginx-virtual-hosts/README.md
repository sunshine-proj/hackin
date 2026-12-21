## Scenario

A tea shop keeps its website, the next version of it, and some statistics on one
server. The next version was secret until yesterday, when a customer asked why
the prices will go up.

## The server

nginx is running in the lab and reads `~/nginx.conf`. It has a block `server` for
each website, and passes requests on to an application behind it.

A browser sends the name of the website in the header `Host`. With `curl`, you can
choose it yourself, and also play a computer of the office:

``` bash
curl -H 'Host: tea.example' http://127.0.0.1:8080/
curl -H 'Host: test.tea.example' http://127.0.0.1:8080/
curl -H 'Host: other.example' http://127.0.0.1:8080/
curl --interface 127.0.5.9 -H 'Host: test.tea.example' http://127.0.0.1:8080/
```

A name that is not published is not a secret. It is in links, in logs, and in the
public lists of certificates.

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes nginx use it.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The public website must
keep working under both of its names.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
