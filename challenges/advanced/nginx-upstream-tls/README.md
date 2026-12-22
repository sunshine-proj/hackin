## Scenario

A tea shop encrypts everything between nginx and its services, and was proud of
it. Then a laptop in the internal network answered for the order service, and
nobody noticed for a week. Encryption with a stranger is still a conversation
with a stranger.

## The servers

nginx is running in the lab and reads `~/nginx.conf`. It asks three services over
HTTPS:

| Path         | Service             | Address          | Certificate signed by           |
| ------------ | ------------------- | ---------------- | ------------------------------- |
| `/orders/`   | `orders.internal`   | 127.0.1.1:9443   | The shop's internal authority   |
| `/payments/` | `payments.example`  | 127.0.1.2:9443   | The payment provider            |
| `/stock/`    | `stock.internal`    | 127.0.1.3:9443   | The shop's internal authority   |

The stock service also has an old port without encryption, 127.0.1.3:9080.

The authorities, and the list of revoked certificates, are in `/srv/tls`.
`openssl x509 -noout -subject -in FILE` shows what a certificate is.

`network` decides who answers at an address. It plays the impostors:

``` bash
network
network orders neighbour
curl http://127.0.0.1:8080/orders/today
network reset
```

Without arguments it shows who answers now, and with a wrong one it lists all
impostors. **Check my work** gives every address back to its honest service.

After you change the configuration, run `apply`. It tests the file and, if it is
valid, makes nginx use it. nginx explains refusals in `/tmp/nginx.log`.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. With the honest services, all three paths must keep
working.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
