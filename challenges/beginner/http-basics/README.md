## Scenario

A members' club has built its own website. Its rules about who may see what
depend entirely on what each visitor's browser says. You are going to say
something else.

## How HTTP works

A browser sends a **request** with a method, a path, and headers:

``` text
GET /news HTTP/1.1
Host: example.localhost
```

The server answers with a **response** that has a status code, headers, and
usually a body:

``` text
HTTP/1.1 200 OK
Content-Type: text/html
```

Codes from 200 mean success, from 300 "look elsewhere", from 400 that the
request was not acceptable, and from 500 that the server failed.

## Your tools

With `curl`, using the address that the lab shows:

``` bash
curl -i http://<your lab>.localhost:8481/
```

Or in the browser: open the lab, open the developer tools, and use the Network
and Console tabs.

## Your task

Find the four flags listed in the objectives. You can do them in any order.

## Scope

Send requests only to the lab's own address. The partner's website does not
exist, and you do not need it.

## If something breaks

Reset the lab. In a browser, also delete the lab's cookies.
