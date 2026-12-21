## Scenario

A delivery service offers an API to its customers. Signing in works well. The
developers were so proud of it that they forgot to ask a second question.

-   **Authentication** asks: who are you?
-   **Authorization** asks: may you do this, to this object?

## Your account

| Name     | Password       |
| -------- | -------------- |
| `player` | `parcel-party` |

## The API

| Method  | Path                | Purpose                                |
| ------- | ------------------- | -------------------------------------- |
| `POST`  | `/api/login`        | Exchange name and password for a token |
| `GET`   | `/api/me`           | Show your account                      |
| `PATCH` | `/api/me`           | Change your display name               |
| `GET`   | `/api/orders`       | List your orders                       |
| `GET`   | `/api/orders/{id}`  | Show one order                         |
| `GET`   | `/api/inbox`        | Read your messages                     |
| `GET`   | `/api/admin/report` | Read the report (administrators only)  |

Set `LAB` to the address that the lab shows, and sign in:

``` bash
LAB=http://<your lab>.localhost:8481
curl -X POST $LAB/api/login -H 'Content-Type: application/json' \
  -d '{"name": "player", "password": "parcel-party"}'
```

Send the token with every other request:

``` bash
curl $LAB/api/orders -H "Authorization: Bearer $TOKEN"
```

## Your task

Find the three flags listed in the objectives. You can do them in any order.
For each one, name the check that is missing and where it belongs.

## Scope

Attack only the lab's own address. You do not need to guess passwords or keys.

## If something breaks

Reset the lab. Tokens from before the reset then stop working, so sign in again.
