# Maintainer notes

## Solution

``` bash
curl -sg 'http://127.0.0.1:8080/report?month=13'
curl -sg 'http://127.0.0.1:8080/staff?key=HACKIN{d76a5781fb5816690ad211c2b0664b81}'
curl -sg 'http://127.0.0.1:8080/staff?key=wrong'
```

-   `report-key`: `HACKIN{d76a5781fb5816690ad211c2b0664b81}`, in the error message of the report page.
-   `staff-note`: `HACKIN{27134f478aebeb03fe10410cce07b418}`, on the staff page, which needs the report key.
-   `support-reference`: `HACKIN{a4ca0e5c7cda751bd1c0ea49ee4397ce}`, in the error message of the staff page with a wrong key.

## Security note

The keys and references are made up. `display_errors` is on, and the error
messages carry keys and paths. PHP's built-in server listens on 127.0.0.1
inside the container, with a read-only root filesystem, no capabilities, and
no network route. The defensive partner `beginner-php-production-settings-001`
covers the repair.
