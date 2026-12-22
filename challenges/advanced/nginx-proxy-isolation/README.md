## Scenario

A tea shop has one nginx in front of everything: its application, the pictures of
its partners, its two branches, and the figures for the office. It saves
configuration by letting the address decide where a request goes. Last week,
somebody read the key of the payment provider from the internal figures, without
ever being in the office.

## The servers

nginx is running in the lab and reads `~/nginx.conf`. Behind it, inside the lab:

| Address         | Server                                                  |
| --------------- | ------------------------------------------------------- |
| 127.0.0.1:8081  | The application, which trusts the header `X-Office`     |
| 127.0.0.1:8083  | Internal figures, only for the office                   |
| 127.0.0.1:8091  | The partner leaf.example                                |
| 127.0.0.1:8092  | The partner pottery.example                             |
| 127.0.0.1:8093  | The north branch                                        |
| 127.0.0.1:8094  | The south branch                                        |

You can change only `~/nginx.conf`. Try what the shop offers. The option
`--path-as-is` keeps `curl` from tidying up the address:

``` bash
url=http://127.0.0.1:8080
curl $url/pictures/leaf.example/tea.jpg
curl -H 'Host: north.shop.example' $url/
curl "$url/api/teas?sort=price"
curl -b customer=anna $url/download/1
curl --interface 127.0.5.9 $url/api/admin
curl --interface 127.0.5.9 $url/metrics/
```

And what visitors also found:

``` bash
url=http://127.0.0.1:8080
curl $url/pictures/127.0.0.1:8081/
curl $url/pictures/leaf.example/new.jpg
curl -H 'Host: metrics.shop.example' $url/
curl --path-as-is "$url/api/admin%20HTTP/1.1%0aX-Office:%20yes%0aX:%20"
```

After you change the configuration, run `apply`. It tests the file and, if it
is valid, makes nginx use it.

## Editing files

Open a file with `nano`, for example `nano nginx.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. Everything in the first list of commands must keep
working, for those who may use it.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
