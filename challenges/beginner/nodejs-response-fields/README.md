## Scenario

"But our website does not show that!" said the parcel service, when a user
quoted a note from the staff. The website did not show it. It only received it.

## The service

The service runs in the lab. Its files are in `~/app`:

-   `routes.mjs` contains a function for each address. This is where you work.
-   `data.mjs` contains the complete records. It needs no change.
-   `server.mjs` receives requests, and `errors.mjs` handles errors. They need no
    change either.

It restarts by itself when you save a file. Send requests with `ask`, which
takes a user, a method, a path, and optionally some content:

``` bash
ask lena GET /me
ask lena PATCH /me '{"displayName": "Lena E."}'
ask lena GET /users
ask lena GET /parcels
```

Compare the answers with what the website shows: a user's own name and address,
the names of other users, and the content and state of parcels.

## Editing files

Open a file with `nano`, for example `nano app/routes.mjs`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

The records will get new internal fields next month. Your repair has to keep
them private as well, although you do not know their names yet.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
