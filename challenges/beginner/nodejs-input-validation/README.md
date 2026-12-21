## Scenario

An online shop takes its orders through a small service written for Node.js. It
trusts every order it receives. The warehouse has begun to ask questions.

## The service

The service runs in the lab. Its files are in `~/app`:

-   `validate.mjs` decides whether an order is valid. This is where most of
    your work happens.
-   `server.mjs` receives requests and sends responses.
-   `products.mjs` contains the catalog.

The service restarts by itself when you save a file. Send orders with
`try-order`:

``` bash
try-order '{"product": "teapot", "quantity": 2, "address": "1 Example Street"}'
try-order '{"product": "teapot", "quantity": -3, "address": ""}'
try-order 'this is not JSON'
```

## Editing files

Open a file with `nano`, for example `nano app/validate.mjs`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Change the function `validateOrder` so that it returns a message for each kind
of invalid order. The service then answers with status 400. The last objective
needs a change in `server.mjs`.

Describe what is allowed, and refuse everything else. A list of forbidden values
is never complete. Valid orders must still be accepted.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
