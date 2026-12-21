## Scenario

A small company keeps its documents in a service that it wrote itself. Everybody
has to sign in, which felt safe, until an intern opened the salary list.

-   **Authentication** asks who you are. This part works.
-   **Authorization** asks what you may do. This part is missing.

## The service

The service runs in the lab. Its files are in `~/app`:

-   `routes.mjs` contains one function for each kind of request. This is where you
    work.
-   `server.mjs` receives requests and finds the user who belongs to a token. It
    needs no change.
-   `data.mjs` contains the users and documents.

It restarts by itself when you save a file. Send requests with `ask`, which
takes a user, a method, a path, and optionally some content:

``` bash
ask ada GET /documents/1
ask cleo GET /documents/1
ask cleo PATCH /me '{"displayName": "Cleo C."}'
```

The users are `ada`, `ben`, `cleo`, and `root`, who is the administrator.
Document 1 belongs to `ada` and is shared with `ben`.

## Editing files

Open a file with `nano`, for example `nano app/routes.mjs`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Add the checks in any order, and select **Check my work** after each. Everything
that is allowed must keep working.

Hiding a button in the user interface is not a check. Anybody can send a request
directly, as you do here, so the server has to decide.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
