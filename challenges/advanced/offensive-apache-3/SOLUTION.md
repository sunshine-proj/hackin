# Maintainer notes

## Solution

``` bash
cd /tmp && openssl req -x509 -newkey rsa:2048 -nodes -keyout me.key -out me.crt -days 1 -subj /CN=me >/dev/null 2>&1
curl -sk https://127.0.0.1:8443/members/ -o /dev/null -w '%{http_code}
'      # 403 without a certificate
curl -sk --cert me.crt --key me.key https://127.0.0.1:8443/members/
curl -sk --cert me.crt --key me.key https://127.0.0.1:8443/members/minutes.txt
curl -sk --cert me.crt --key me.key https://127.0.0.1:8443/members/keys.txt
```

-   `members-index`: `HACKIN{985a703f09b68098c3348c2d6a0e7003}` on the members index.
-   `members-minutes`: `HACKIN{1fbdf597df0b7f6aa6a93b16442607b9}` in `minutes.txt`.
-   `members-keys`: `HACKIN{08c909dc381e7e2f8b169a81b32e0e35}` in `keys.txt`.

`SSLVerifyClient optional_no_ca` accepts any certificate, and `Require expr "-n %{SSL_CLIENT_CERT}"`
checks only that one was sent. The check should use `optional` with a trusted CA, and require `SSL_CLIENT_VERIFY` to be `SUCCESS`.

## Security note

The certificate is made up, and the server certificate is generated at build time.
Apache runs as uid 1000 with a read-only root filesystem, no capabilities, and no
network route. The defensive partner `advanced-apache-side-doors-001` covers the repair:
a trusted CA and a check of the verification result.
