## Scenario

A parcel service grew quickly. Its developers added helpers on the way, and always
meant to remove them. Now a security company has sent a friendly letter with a
copy of the database password.

## The service

The service runs in the lab. Its files are in `~/app`:

-   `routes.mjs` contains a function for each address.
-   `errors.mjs` decides what users learn about errors.
-   `server.mjs` receives requests, and `data.mjs` contains the data. They need no
    change.

It restarts by itself when you save a file. Send requests with `ask`, which
takes a user, a method, a path, and optionally some content. The user `nobody` has
not signed in:

``` bash
ask lena GET /v2/orders
ask lena POST /v2/orders '{"content": "Kettle"}'
ask nobody GET /v1/orders
ask nobody GET /debug
ask nobody GET /health
ask lena POST /v2/orders 'this is not JSON'
```

## Editing files

Open a file with `nano`, for example `nano app/routes.mjs`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

Everything that users and the monitoring need must keep working. It is not enough
to stop linking to an address. Attackers try common names such as `/debug` as a
matter of routine.

On a real system, you would also replace the password, because it has been
public.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
