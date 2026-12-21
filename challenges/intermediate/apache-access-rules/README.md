## Scenario

A city archive has put its new website online. The public may read articles and
send pictures. The reports are for the office, and one area is for the manager
alone. The person who set up the server left these rules for later.

## The server

Apache is running in the lab and reads `~/httpd.conf`. The website is in
`/srv/site`, which you can read but not change.

Send requests as a visitor would:

``` bash
curl -i http://127.0.0.1:8080/admin/
curl -i http://127.0.0.1:8080/uploads/
curl -i -X POST http://127.0.0.1:8080/api/items.json
```

You can also play somebody else. The first command comes from the office
network, and the second one signs in:

``` bash
curl -i --interface 127.0.5.9 http://127.0.0.1:8080/reports/
curl -i --user manager:paper-lantern http://127.0.0.1:8080/admin/
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes Apache use it.

## Editing files

Open a file with `nano`, for example `nano httpd.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The public pages must keep working.

A real server would also use HTTPS, because this kind of sign-in sends the
password with every request. The lab has no HTTPS, so this is left out here.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
