## Scenario

Every few months, somebody added a rule to the configuration of a tea shop. Each
one worked when it was tested. This morning, the contract with the landlord was
the first result of a search engine.

## The server

nginx is running in the lab and reads `~/nginx.conf`. The files are in `/srv/site`,
and everything else comes from an application that you cannot change.

nginx selects one block `location` for each request:

1.  A block with `=`, if the address is exactly the same.
2.  Otherwise, it remembers the block with the longest matching beginning. If that
    block has `^~`, it is selected.
3.  Otherwise, the first matching regular expression, with `~` or `~*`.
4.  Otherwise, the block from step 2.

Look at some addresses, as a visitor and as a computer of the office. The option
`--path-as-is` keeps `curl` from tidying up the address:

``` bash
url=http://127.0.0.1:8080
curl $url/admin
curl $url/admin/users
curl $url/private/notes.txt
curl $url/private/contract.pdf
curl --path-as-is $url/api../internal/
curl -X DELETE $url/orders/today
curl --interface 127.0.5.9 $url/admin
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes nginx use it.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The website, the
downloads, the interface, and the orders must keep working.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
