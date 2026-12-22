# Maintainer notes

## Solution

``` bash
curl -s -X POST http://127.0.0.1:8080/office/index.html
curl -s -X POST http://127.0.0.1:8080/office/payroll.txt
curl -si -X OPTIONS http://127.0.0.1:8080/office/ | grep -i x-office
```

-   `post-office`: `HACKIN{c53f2e0c67453cdb224551421bff1c9d}`, in `site/office/index.html`.
-   `post-payroll`: `HACKIN{45eff129491b2ca7765a150351761e6c}`, in `site/office/payroll.txt`.
-   `options-header`: `HACKIN{f7b09b172a91b6ea05297803ed336f27}`, in the header `X-Office-Note`, set for the office folder.

The rule is `<Limit GET HEAD>`, so POST and OPTIONS need no sign-in.

## Security note

The key and note are made up. The rule that covers only GET and HEAD is the
weakness. Apache runs as uid 1000 with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`intermediate-apache-access-rules-001` covers the repair.
