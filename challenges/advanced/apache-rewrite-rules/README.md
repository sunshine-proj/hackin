## Scenario

The city archive replaced a dozen small programs with a dozen lines of
`mod_rewrite`. The addresses are short, and the server is fast. Then a newspaper
quoted a draft that was never published, and the staff directory turned up on a
website that has no right to it.

## The server

Apache is running in the lab and reads `~/httpd.conf`. Its rules lead to:

| Address                  | Leads to                                              |
| ------------------------ | ----------------------------------------------------- |
| `/show/...`              | Pages of `/srv/site`, without `.html`                 |
| `/office/`               | The office area, `/srv/site/office`                   |
| `/publications/...`      | Files of `/srv/archive/publications`                  |
| `/catalog/...`           | The catalog service on port 8081                      |
| `/search/...`            | The program `/srv/cgi-bin/search.pl`                  |

Port 8082 belongs to another internal service, the staff directory. You can
change only `~/httpd.conf`.

Look at some addresses, as a visitor and as a computer of the office. The option
`--path-as-is` keeps `curl` from tidying up the address:

``` bash
url=http://127.0.0.1:8080
curl $url/show/archive/1890
curl $url/publications/1890/map.html
curl $url/catalog/books.json
curl $url/search/bridges
curl $url/search/city%20map
curl --interface 127.0.5.9 $url/office/plans.html
curl --interface 127.0.5.9 $url/search/plans
```

The fourth search does not work yet, although it should. After you change the
configuration, run `apply`. It tests the file and, if it is valid, makes Apache
use it. Apache explains refusals in `/tmp/error.log`.

## Editing files

Open a file with `nano`, for example `nano httpd.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. Every address in the table must keep working for those who
may use it.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
