# Maintainer notes

## Solution

``` bash
curl -s -H 'Host: intranet.archive.example' http://127.0.0.1:8080/
curl -s -H 'Host: intranet.archive.example' http://127.0.0.1:8080/minutes.txt
curl -s -H 'Host: intranet.archive.example' http://127.0.0.1:8080/files/contacts.txt
```

-   `intranet-home`: `HACKIN{ec5c45d4e8074d7170abe27ea9589324}` on the intranet home page.
-   `minutes`: `HACKIN{e75585dfcaf9e7d3a3e8c5042e8be0e3}` in `intranet/minutes.txt`.
-   `contacts`: `HACKIN{3bf1e2bb164e333beeedfdc36aa12641}` in `intranet/files/contacts.txt`.

The public home page names the intranet in an HTML comment.

## Security note

The tags and names are made up. The intranet has no sign-in, which is the
weakness. Apache runs as uid 1000 with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`intermediate-apache-virtual-hosts-001` covers the repair: an intranet that
requires a sign-in and is kept off the public names.
