## Scenario

A tea shop runs its service on several servers, and wanted none of them to remember
anything. So the service gives each customer their quote as a *state*, a piece of
text that the customer sends back to order. The text carries a checksum, so nobody
worried. Last week, a teapot was sold for one cent.

## The service

The service runs in the lab. Its files are in `~/app`:

| File          | Purpose                                                    |
| ------------- | ---------------------------------------------------------- |
| `state.mjs`   | Turns content into a state, and a state back into content  |
| `orders.mjs`  | Makes quotes, and places orders                            |
| `config.mjs`  | The secret for signatures, and how long a state may live   |

`server.mjs` receives the requests, and `store.mjs` stands in for the database.
Neither needs a change, but read them: `store.mjs` has functions that you will
need. `errors.mjs` contains `sendError`, which ends a request with a status.

The service restarts by itself when you save a file, and then forgets all orders.
`ask` sends a request as a user:

``` bash
ask ada GET /items
ask ada POST /quotes '{"item": "teapot", "quantity": 1}'
ask ada POST /orders '{"state": "..."}'
ask ben POST /drafts '{"note": "Happy birthday"}'
ask ben POST /drafts/open '{"state": "..."}'
ask root GET /report
```

The users are `ada`, `ben`, who is a member and pays 10 percent less, and `root`,
who may read the report. A draft is the message for a gift, which the customer
keeps until the order. The service writes its errors to `/tmp/server.log`.

Look at a state with `echo '...' | cut -d. -f1 | base64 -d`.

## Editing files

Open a file with `nano`, for example `nano app/state.mjs`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Repair the files in any order, and select **Check my work** after each. Customers
must still be able to see the items, get quotes, order, and keep drafts. The check
starts its own copy of the service, with a clock that it can move forward.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
