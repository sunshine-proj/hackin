## Scenario

A small company sells gift cards. Users have a balance, redeem vouchers, and pay
through a payment provider. At the end of the month, the balances are higher than
the income. The input is validated everywhere, so somebody must be using the
service in a way that nobody thought of.

## The service

The service runs in the lab. Its files are in `~/app`, and each objective concerns
one of them:

| File           | Purpose                                             |
| -------------- | --------------------------------------------------- |
| `tokens.mjs`   | Reads the signed tokens that identify users         |
| `payments.mjs` | Receives messages from the payment provider         |
| `vouchers.mjs` | Redeems vouchers                                    |
| `settings.mjs` | Merges changes into a user's settings               |
| `body.mjs`     | Reads the body of every request                     |

`server.mjs` receives the requests, and `store.mjs` stands in for the database.
Neither needs a change, but read them: `store.mjs` has functions that you will
need. `config.mjs` contains the secrets for the signatures, and `errors.mjs` the
function `sendError`, which ends a request with a status.

The service restarts by itself when you save a file, and then forgets all
balances. `ask` sends a request as a user, and `pay` sends a message as the
payment provider would. The last number is its age in seconds:

``` bash
ask ada GET /me
ask ada POST /vouchers/SPRING-10
ask ada PATCH /settings '{"mail": {"news": false}}'
pay ada 20 payment-1
pay ada 20 payment-1 3600
TOKEN=nonsense ask ada GET /me
for i in 1 2 3 4 5; do ask ben POST /vouchers/SUMMER-25 & done; wait
```

The users are `ada`, `ben`, and `root`, who is the administrator. The service writes
its errors to `/tmp/server.log`.

## Editing files

Open a file with `nano`, for example `nano app/tokens.mjs`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Repair the files in any order, and select **Check my work** after each. Everything
that honest users and the payment provider do must keep working.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
