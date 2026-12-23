# Example applications

Small, fictional applications for building challenges. They work as they
should and have no deliberate weakness. See
[ADR 0016](../docs/adr/0016-example-applications.md).

| Application       | Technology    | Ordinary use                                                             |
| ----------------- | ------------- | ------------------------------------------------------------------------ |
| `file-server`     | Linux         | An office keeps files, runs scripts by schedule, and logs sign-ins       |
| `tea-shop`        | PHP           | Visitors search products. Customers sign in, order, and store a picture  |
| `front-proxy`     | nginx         | Serves a public website, and a test website for the office only          |
| `city-archive`    | Apache        | Public articles and uploads, and an area for the office with a password  |
| `shop-database`   | PostgreSQL    | Shops share a database. Website, support, and accounting have own rights |
| `parcel-api`      | Node.js       | Customers see their orders. A payment provider reports payments          |
| `booking-service` | Python, MySQL | Travellers see ferry departures, and book seats                          |

The help desk for Python is in `challenges/intermediate/python-input` and
`challenges/intermediate/python-safe-input`.

Each image contains `check-usage`, which is the exact description of the
ordinary use. Run it for all applications, or for one:

``` bash
scripts/check-example-apps.sh
scripts/check-example-apps.sh tea-shop
```

All names, passwords, and data are made up. Do not use them, or this code, for
a real service.
