## Scenario

A city archive has a public website. When it needed an intranet, somebody put it
on the same server, because there was room. A visitor has now called to ask
whether the phone numbers of the staff are supposed to be public.

## The server

Apache is running in the lab and reads `~/httpd.conf`. It selects a block
`VirtualHost` by the name in the header `Host`. The files are in `/srv/sites` and
`/srv/backup`, and you cannot change them.

| Name                                         | Website                       |
| -------------------------------------------- | ----------------------------- |
| `archive.example` and `www.archive.example`  | The public website            |
| `intranet.archive.example`                   | The intranet, for the office  |

With `curl`, you can choose the name yourself, and also play a computer of the
office:

``` bash
url=http://127.0.0.1:8080
curl -H 'Host: archive.example' $url/hours.html
curl $url/phones.txt
curl -H 'Host: archive.example' $url/intranet/phones.txt
curl -H 'Host: archive.example' $url/backup/database.txt
curl --interface 127.0.5.9 -H 'Host: intranet.archive.example' $url/
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes Apache use it.

## Editing files

Open a file with `nano`, for example `nano httpd.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. Both websites must keep
working for those who may use them.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
