# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/office/
curl -s http://127.0.0.1:8080/office/forms.txt
curl -s http://127.0.0.1:8080/office/roster.txt
```

-   `office-index`: `HACKIN{aa756ce42c9bea74223b11826176d65d}` on the office index.
-   `forms`: `HACKIN{0195fbda069cf8ebe60cae4961f1b07a}` in `site/office/forms.txt`.
-   `roster`: `HACKIN{97b7b854b3a21c940ba2aa53acbd47a1}` in `site/office/roster.txt`.

The lab's own terminal comes from 127.0.0.1, which the rule `Require ip` lists as
the office network. The sign-in is then not asked for at all.

## Security note

The tags and the network are made up. The rule for `127.0.0.0/8` is the weakness,
because it was meant to be combined with the sign-in. Apache runs as uid 1000 with a
read-only root filesystem, no capabilities, and no network route. The defensive
partner `intermediate-apache-access-rules-001` covers the repair; the advanced
partner `advanced-apache-side-doors-001` covers the combination of rules.
