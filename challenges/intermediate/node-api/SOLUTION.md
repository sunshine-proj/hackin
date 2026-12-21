# Maintainer notes

## Solution

Sign in as described in the guide and set `TOKEN`.

-   `object-access`: the player's order is 1003. `GET /api/orders/1001`
    returns another customer's order. `HACKIN{4381ff70241b6657a3b4331af8d69db3}`
-   `mass-assignment`: `PATCH /api/me` with `{"role": "admin"}`, then
    `GET /api/admin/report`. `HACKIN{2c6ee226d5561ea1073a7f9b9e650b12}`
-   `forged-token`: orders contain `"handledBy": 7`, the support account. Join
    the base64url of `{"alg":"none"}`, the base64url of `{"sub":7}`, and
    nothing, with dots between them. `GET /api/inbox` with this token returns
    `HACKIN{afa0be697aa2f12f398ad8a20d262c3c}`

A forged token for account 1, the administrator, also opens the report.

## Security note

The API keeps its data in memory and uses only Node.js itself, without other
packages. Players reach port 8080 through the lab proxy. It runs as uid 1000
without capabilities, on a read-only filesystem without any writable mount. The
key for tokens is random at every start.

## Limits

128 MiB of memory, half a CPU, and 32 processes. Request bodies are limited to
10 kB.
