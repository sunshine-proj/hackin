## Scenario

A shop moved behind a load balancer, got a cache, and became fast. Then a
customer saw somebody else's name on her account page, and a password link led to
a website that nobody knew. The application cannot be changed this week, so nginx
has to solve it.

## The server

Visitors reach nginx through a load balancer, and nginx asks the application:

``` text
visitor -> load balancer (127.0.7.1) -> nginx (8080 and 8443) -> application (8081)
```

nginx is running in the lab. Its configuration is `~/nginx.conf`, which includes
`~/shop.conf` twice. You cannot change the application.

Send requests with `visit`. It is `curl`, with the difference that every name
leads to this lab:

``` bash
visit -i https://shop.example:8443/products
visit -b session=anna https://shop.example:8443/account
visit -H 'Host: evil.example' https://shop.example:8443/reset-password
visit --interface 127.0.7.1 -H 'X-Forwarded-For: 10.20.3.4' https://shop.example:8443/admin/
```

The cookie `session` tells the application who has signed in. The last command
plays the load balancer, which reports a visitor from the office. If a visitor
sends the header `X-Forwarded-For` too, the load balancer adds the real address at
its end.

After you change the configuration, run `apply`. It tests the files, empties the
cache, and restarts nginx.

## Editing files

Open a file with `nano`, for example `nano shop.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The shop must keep working under its own name.

The certificate is made for this lab, so `visit` accepts it without checking.
Redirects may lead to `https://shop.example` with or without the port 8443.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
