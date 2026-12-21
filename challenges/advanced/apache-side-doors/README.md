## Scenario

You secured the archive's website a while ago. Since then, it has got a stock
list, uploads, old links, and a partner. Each change was small, and each came with
a rule. Now the plans for the new building are in the newspaper.

## The server

Apache is running in the lab and reads `~/httpd.conf`. It offers the same website
without encryption on port 8080, and with HTTPS on port 8443. The files are in
`/srv/site`, and you cannot change them.

`visit` is `curl`, but accepts the lab's certificate:

``` bash
visit -i http://127.0.0.1:8080/uploads/photo.sh.txt
visit -u manager:paper-lantern http://127.0.0.1:8080/internal/plans.html
visit --interface 127.0.5.9 http://127.0.0.1:8080/payroll/
visit -x http://127.0.0.1:8080 http://127.0.0.1:8082/
visit -E /srv/tls/clients/library.pem https://127.0.0.1:8443/partners/
```

The third command comes from the office network. The fourth uses the server as a
proxy to reach an internal service on port 8082. The last one shows a
certificate.

There are three certificates in `/srv/tls/clients` for your tests:

| File          | Whose it is                                                      |
| ------------- | ---------------------------------------------------------------- |
| `library.pem` | The city library, the only current partner                       |
| `former.pem`  | A former partner, signed by the same authority and still valid   |
| `forged.pem`  | Somebody who calls themselves city-library, signed by themselves |

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes Apache use it. Apache explains refusals in `/tmp/error.log`.

## Editing files

Open a file with `nano`, for example `nano httpd.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. Public pages, the stock list, and the old links that begin
with `/old/` must keep working.

Passwords belong on HTTPS only. To keep the lab short, the rules for the plans
and the salaries apply to both ports.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
