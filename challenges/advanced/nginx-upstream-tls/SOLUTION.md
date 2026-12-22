# Maintainer notes

## Solution

In `~/nginx.conf`, the location `/orders/` becomes:

``` nginx
location /orders/ {
    proxy_pass https://127.0.1.1:9443;
    proxy_ssl_verify on;
    proxy_ssl_trusted_certificate /srv/tls/internal-ca.crt;
    proxy_ssl_crl /srv/tls/internal.crl;
    proxy_ssl_server_name on;
    proxy_ssl_name orders.internal;
}
```

In `/payments/`, trust `/srv/tls/provider-root.crt` instead of all authorities. In
`/stock/`, remove `error_page` and the named location.

-   `orders-identity`: verification with the internal authority and the fixed
    name. With `proxy_ssl_name $host`, the honest service fails for ordinary
    visitors, and a visitor who sends `Host: printer.internal` makes nginx
    accept the neighbour's certificate. The check also tries a self-signed and
    an expired certificate.
-   `stolen-certificate`: the list of revoked certificates. Verification alone
    accepts the stolen certificate, which is otherwise valid.
-   `payments-authority`: the provider's root. The provider signs with an
    intermediate authority, which its server sends along, so the default
    `proxy_ssl_verify_depth 1` is enough.
-   `stock-fallback`: no fallback. Replacing it with HTTPS without verification
    is no better, which the end-to-end test tries.

## How the impostors work

`backends.conf` reads the certificate of each address at every connection, because
its path contains a variable, and `network` switches a symbolic link in
`/tmp/network`. Session caches, tickets, and keep-alive are off, so that no
connection outlives a switch. The check holds a lock while it switches, and gives
every address back to its honest service when it ends.

## Security note

Players use a shell as uid 101 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. nginx and
the servers behind it listen only inside the container and return fixed texts.
The authorities and their keys are created with the image and used nowhere else.
The keys of the internal authority and the provider are deleted. The workshop's
key stays readable, because it is part of the story.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

64 MiB of memory, half a CPU, and 64 processes.
